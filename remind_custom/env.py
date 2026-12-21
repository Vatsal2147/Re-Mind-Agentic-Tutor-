import random
from memory_model import SimulatedStudent, retention_area, FORGOT

#lets check if the RL model makes a good scheduling decision or not.

class SpacedReptitionEnv:
    def __init__(self, horizon = 60, reward_mode = "proven_days", seed= None, **reward_kwargs):
        self.horizon = horizon
        self.reward_mode = reward_mode
        self.reward_kwargs = reward_kwargs
        self.seed = random.Random(seed)
    
    def reset(self, difficulty = None):
        self.student = SimulatedStudent()