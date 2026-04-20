import osmnx as ox

print("Loading map...")

G = ox.graph_from_place("Bangalore, India", network_type='drive')

print("Map ready!")

def get_road_direction(lat, lon):
    try:
        node = ox.distance.nearest_nodes(G, lon, lat)
        edges = list(G.edges(node, data=True))

        for edge in edges:
            if 'bearing' in edge[2]:
                return edge[2]['bearing']

        return None
    except:
        return None