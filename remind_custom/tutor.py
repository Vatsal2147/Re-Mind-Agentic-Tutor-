# this file coordinates with all of the files jo bh iiske pehl bani hai, llm, qlearning, prompts, everything.
import json
import os
import time
import prompts
import qlearning
import env
from memory_model import FORGOT, HARD, EASY 


DAY_SECONDS = float(os.getenv("REMIND_DAY_SECONDS", 86400))



class Tutor:
    def __init__(
        self,
        llm,
        store_path="memory.json",
        q_path=None,
        scheduler="rl",
        learn_online=True,
        pretrained_path="q_table.json"
    ):
        self.llm = llm
        self.store_path = store_path
        self.q_path = q_path
        self.scheduler = scheduler
        self.learn_online = learn_online
        self.items = self._load()

        if self.q_path and os.path.exists(self.q_path):
            self.agent = qlearning.QLearningAgent.load(
                self.q_path, epsilon=0.05
            )

        elif pretrained_path and os.path.exists(pretrained_path):
            self.agent = qlearning.QLearningAgent.load(
                pretrained_path, epsilon=0.05
            )

        elif pretrained_path is None:
            self.agent = qlearning.QLearningAgent(
                env.N_STATES,
                env.N_ACTIONS,
                epsilon=0.1
            )

        else:
            raise FileNotFoundError(
                f"Pretrained Q-table not found: {pretrained_path}"
            )

    def _load(self):
        if not self.store_path:
            return []

        if not os.path.exists(self.store_path):
            return []

        try:
            with open(self.store_path, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []

    def save(self):
        if self.store_path:
            with open(self.store_path, "w") as f:
                json.dump(self.items, f, indent=2)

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
        if not isinstance(info, dict):
            info = {
        "topic": question[:40],
        "fact": answer[:200]
        }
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
            return f"You are currently in offline mode: What do you remember about {item['topic']}?"
        prompt = prompts.QUIZ.format(topic = item["topic"], fact = item["fact"])
        messages = [{"role":"user", "content": prompt}]
        return self.llm.chat(messages)
    
    def grade_and_learn(self, item, question, answer, now=None):
        now = time.time() if now  is None else now
        prompt = prompts.GRADE.format(fact = item["fact"], question = question, answer = answer)
        response = self.llm.json(prompt, fallback = None )
        if not isinstance(response, dict):
            return None
    
        grade = response.get("grade")
        
        if type(grade) is not int or grade not in (FORGOT, HARD,  EASY):
            return None
        #grade can be very mistructured
        
        elapsed_days = (now-item["last_review"])/DAY_SECONDS
        
        s = env.state_id(item["streak"], item["last_grade"])
        a = item["gap_action"]

        r = env.reward("proven_days", elapsed_days, grade)
        
        if grade != FORGOT:
            item["streak"]+=1
        else:
            item["streak"] = 0
            
        item["last_grade"] = grade
        item["last_review"] = now
        
        item["history"].append({
        "t": now,
        "grade": grade,
        "reward": round(r, 2),
        "gap_days": round(elapsed_days, 2)
            })
        
        s_next = env.state_id(item["streak"], item["last_grade"])
        
        if self.learn_online and self.scheduler == "rl":
            self.agent.update(s, a, r, s_next, done=False) #updates the q table in the RAM
                 
        gap = self.choose_gap(item)
        self.save()
        return grade, response.get("feedback", ""), r, gap
    
    
        
        
       
        
        
        
        
    