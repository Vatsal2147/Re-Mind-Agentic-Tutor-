import json
import random

class QLearningAgent:
    def __init__(self, N_STATES, N_ACTIONS, alpha = 0.1, gamma = 0.95, epsilon = 1.0, epsilon_min = 0.05, epsilon_decay = 0.9998, seed = None):
        
            self.q = [[0.0]*N_ACTIONS for i in range(N_STATES)]
            self.N_ACTIONS = N_ACTIONS
            self.alpha = alpha
            self.gamma = gamma
            self.epsilon, self.epsilon_min, self.epsilon_decay = epsilon, epsilon_min, epsilon_decay
            self.rng = random.Random(seed)
            
    def act(self, s,greedy=False):
        if not greedy and self.rng.random() < self.epsilon:
            return self.rng.randrage(self.N_ACTIONS)
        row = self.q[s]
        best = max(row)
        return self.rng.choice([a for a, v in enumerate(row) if v==best]) #if there are equal Q values we randomly select one of them
    
    def update(self, s, a, r, s_next, done):
        if done:  #done matlab it is on the last step, so there is NO next state, so NO Q(s',a')
            target = r
        else:
            r + self.gamma*max(self.q[s_next])
        self.q[s][a] = self.q[s][a] + self.alpha*(target-self.q[s][a])
    
    
    
    def decay(self):
        self.epsilon = max(self.epsilon_min, self.epsilon*self.epsilon_decay)
        
    def save(self, path): #to save q table on disk so we can save our training  
        with open(path, "w") as f:
            json.dump({"q":self.q, "epsilon":self.epsilon}, f, indent =1)
    
    @classmethod
    def load(cls, path, **kw):
        with open(path) as f:
            data = json.load(f)
                
        