import random
from memory_model import SimulatedStudent, retention_area, FORGOT

#lets check if the RL model makes a good scheduling decision or not.

GAPS = [1,2,4,7,14,30]
N_ACTIONS = len(GAPS)
MAX_STREAK = 5
N_STATES = (MAX_STREAK+1)*3

def state_id(streak,grade):
    return min(streak, MAX_STREAK)*3 + grade

def reward(mode, gap, grade, review_cost = 1.0, fail_weight = 2.0):
    recalled = grade != FORGOT
    
    if mode == "proven_days":
        if recalled:
            reward = gap - review_cost
        else:
            reward = -fail_weight * gap - review_cost
    elif mode == "correct_count":
        if recalled:
            reward = 1.0
        else:
            reward = 0.0
            
    elif mode == "long_gaps":
        reward = gap
    else:
        raise ValueError("Unknown reward mode")
    
    return reward
    
        
class SpacedRepetitionEnv:
    def __init__(self, horizon = 60, reward_mode = "proven_days", seed= None, **reward_kwargs):
        self.horizon = horizon
        self.reward_mode = reward_mode
        self.reward_kwargs = reward_kwargs
        self.rng = random.Random(seed)
    
    def reset(self, difficulty = None):
        self.student = SimulatedStudent(difficulty=difficulty, rng = self.rng)
        
        self.day = 0
        self.streak = 0
        self.grade = FORGOT 
        self.n_reviews =0
        self.remembered_days = 0.0
        self.exam_passed = None
        return state_id(self.streak, self.grade)
    
    def step(self, action):
        gap = min(self.horizon - self.day, GAPS[action])
        self.remembered_days += retention_area(gap, self.student.stability)
        grade, p = self.student.review(gap)
        self.day += gap
        self.n_reviews += 1
        if grade != FORGOT:
            self.streak +=1
        else:
            self.streak = 0
        self.grade = grade
        
        r = reward(self.reward_mode, gap, grade, **self.reward_kwargs)
            
        done = self.day >= self.horizon 
        
        if done:
            self.exam_passed = grade != FORGOT
        
        
        info = {
            "gap": gap,
            "grade": grade,
            "p": p,
            "day": self.day
            
        } 
        
        return state_id(self.streak, self.grade), r, done, info 
    
    def metrics(self):
        return{
            "reviews": self.n_reviews,
            "retention": self.remembered_days/self.horizon,
            "exam_pass":bool(self.exam_passed)
        }
        
        
        