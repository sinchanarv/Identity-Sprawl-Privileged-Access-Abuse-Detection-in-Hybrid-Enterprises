import networkx as nx

class PrivilegeCalculator:
    def __init__(self, group_edges):
        self.graph = nx.DiGraph()
        self.graph.add_edges_from(group_edges)
        
    def get_effective_privilege(self, group_name):
        if group_name == "Domain Admins": return "High"
        if group_name not in self.graph: return "Low"
        try:
            if nx.has_path(self.graph, group_name, "Domain Admins"): return "High"
        except nx.NetworkXNoPath:
            pass
        return "Low"