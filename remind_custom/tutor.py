# this file coordinates with all of the files jo bh iiske pehl bani hai, llm, qlearning, prompts, everything.
import json
import os
import time
import prompts
import qlearning
import env


DAY_SECONDS = float(os.getenv("REMIND_DAY_SECONDS", 60))


class Tutor:
    def __init__(self, llm, store_path = "memory.json", q_path = None, scheduler = "rl", learn_online = True):
        self.llm = llm
        self.store_path = store_path
        self.q_path = q_path
        self.scheduler = scheduler
        self.learn_online = learn_online
        self.items = self._load()
        
        if self.q_path and os.path.exists(self.q_path):
            self.agent = qlearning.QLearningAgent.load(self.q_path, epsilon=0.05)
            
    
    def _load(self):
        if not os.path.exists(self.store_path):
            return []
        try:
            with open(self.store_path, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    
    def save(self):
        with open(self.store_path, "w") as f:
            json.dump(self.items, f, indent = 2)
        if self.q_path:
            self.agent.save(self.q_path)
            
    def choose_gap(self,item):
        streak, lastgrade = item["streak"], item["last_grade"]       
        s = env.state_id(streak, lastgrade)
            
        if self.scheduler == "leitner":
            a = min(streak, len(env.GAPS)-1)    
        else:
            a = self.agent.act(s, not self.learn_online)
        item["gap_action"] = a
        item["next_due"] = time.time() + DAY_SECONDS*env.GAPS[a]
        
        return env.GAPS[a] 
    
    def due_items(self, now=None):
        now = time.time() if now is None else now
        due = [item for item in self.items if item["next_due"]<= now] #creates a list of dictinaries of all items that are overdue
        due.sort(key=lambda item: item["next_due"])
        return due
    
    def remember(self, question, answer):
        prompt = prompts.EXTRACT.format(question = question, answer = answer)
        info = self.llm.json(prompt, fallback={"topic":question[:40], "fact":answer[:200]})
        item = {
            "topic":info.get("topic", question[:40]),
            "fact": info.get("fact", answer[:200]),
            "streak": 0,
            "last_grade":0,
            "last_review":time.time(),
            "history": []
        }
        self.choose_gap(item)
        self.items.append(item)
        self.save()
        return item
    
    def make_quiz(self, item):
        if self.llm.offline:
            return f"You are currently in offline mode: What do you remember about {item["topic"]}?"
        prompt = prompts.QUIZ.format(topic = item["topic"], fact = item["fact"])
            
    
        
        
        
        
       
        
        
        
        
    