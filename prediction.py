# This is a song prediction model
# This is my second model and first with a classification model
# I haven't yet decided the no. of inputs yet.
# As recieved in a advice, i'll first use k-nearest neighbour(knn) algroithm

import numpy
import pandas as pd

# I am using train_test_split() functiom to split data into
# 70% training and 30% testing
from sklearn.model_selection import train_test_split
# Yet to identify what does the nearest neighbour dxn do
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler 

features = ['release_year', 'language', 'genre', 'singer_1', 'co_singer']

