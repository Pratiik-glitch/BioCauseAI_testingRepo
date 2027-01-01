"""Entity co-occurrence graph, kept free of Streamlit so it can be tested."""
import networkx as nx
from pyvis.network import Network


def extract_entities(text, nlp):
    """Return (diseases, chemicals) found in the text, lower-cased and de-duplicated."""
    doc = nlp(str(text))
    diseases = {ent.text.lower() for ent in doc.ents if ent.label_ == "DISEASE"}
    chemicals = {ent.text.lower() for ent in doc.ents if ent.label_ == "CHEMICAL"}
    return diseases, chemicals


def build_graph(abstracts, nlp):
    """Link each disease to each chemical; weight is the number of abstracts sharing both."""
    G = nx.Graph()
    for abstract in abstracts:
        diseases, chemicals = extract_entities(abstract, nlp)
        for d in diseases:
            G.add_node(d, group="disease", color="#ff4d4d", title="Disease")
        for c in chemicals:
            G.add_node(c, group="chemical", color="#4da6ff", title="Chemical/Drug")
        for d in diseases:
            for c in chemicals:
                if G.has_edge(d, c):
                    G[d][c]["weight"] += 1
                else:
                    G.add_edge(d, c, weight=1, title="Co-occurs with")
    return G


def save_graph_html(G, path, height="600px"):
    """Write the interactive map. PyVis edits edge data in place, so it gets a copy."""
    net = Network(height=height, width="100%", bgcolor="#222222", font_color="white")
    net.from_nx(G.copy())
    net.repulsion(node_distance=150, central_gravity=0.2, spring_length=200)
    net.save_graph(path)


def strongest_edges(G, limit=30):
    """Edges sorted by weight, strongest first."""
    return sorted(G.edges(data=True), key=lambda e: e[2]["weight"], reverse=True)[:limit]


def summarize_edges(edges):
    return "\n".join(f"- {u} is linked to {v} ({d['weight']} times)" for u, v, d in edges)
