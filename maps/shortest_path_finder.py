import numpy as np
from scipy.spatial import cKDTree
import logging
from django.conf import settings

from ..utils.graph_hopper_helper import GraphHopperHelper
logging.basicConfig(level=logging.DEBUG)

class PathFinder:
    _PATH = "https://maps.googleapis.com/maps/api/directions/json?origin=35.5207,35.7915&destination=33.5138,36.2765&key=YOUR_API_KEY"
    def __init__(self, data, start ):
        self.start = start
       
        self.coordinates_list = [(item['coordinates'][1],item['coordinates'][0]) for item in data]
        tree = cKDTree(self.coordinates_list)
        distances, indices = tree.query(start, k=3)
        self.goals = [(self.coordinates_list[indx])for indx in indices]
       
        print("Graph loaded and simplified.")
        
    def find_path(self):
        return GraphHopperHelper.get_route(self.start,self.goals[1])
