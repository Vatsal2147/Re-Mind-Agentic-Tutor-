import math
import random

FORGOT, HARD, EASY = 0,1,2
MIN_STABILITY = 0.2
MAX_STABILITY = 365
GRADE_NAMES = ["Forgot", "Hard", "Easy"]

def recall_prob(elapsed_time:float, stability: float) -> float:
    """Probablity of remembering an item since the last review"""
    return 0.9**(elapsed_time/stability)
def update_stability(stability:float, difficulty: float, recall_probablity: float, recalled:bool):
    if not recalled :
        stability = stability/2
    else:
        stability = stability*(1+(2-1.8*difficulty)*(1+2*(1-recall_probablity)))
    
    stability = min(MAX_STABILITY, max(MIN_STABILITY, stability))
    return stability

class SimulatedStudent:
    def __init__(self, difficulty = None, rng = None):
        self.rng = rng or random.Random()
        self.difficulty = self.rng.uniform(0.0, 1.0) if difficulty is None else difficulty
        
        self.stability = 0.3 + 1.2*(1-self.difficulty)
        
    def review(self, gap):
        p = recall_prob(gap, self.stability)
        
        forgot = p < self.rng.random()
        
        if forgot:
            grade = FORGOT
            
        else:
            felt_hard = self.rng.random() < (1-p) + 0.1
            grade = HARD if felt_hard else EASY
        self.stability = update_stability(self.stability, self.difficulty, p, not forgot )
        return grade, p
    
def retention_area(gap ,stability):
        p = recall_prob(gap, stability)
        return stability*(1-p)/(-math.log(0.9))    
    