#contains alternative scheduling strategies that we can benchmark against our LLMs

#each scheduler receives the streak and previous grade.
from env import GAPS, MAX_STREAK, state_id
from memory_model import EASY

def fixed(days):
    a = GAPS.index(days)
    return lambda streak, grade:a #always take in streak and grade as input but that dosent impact its decision

def Leitner(streak, grade):
    return min(streak, len(GAPS)-1)

def leitner_plus(streak,grade):

    if grade == EASY:
        return min(streak+1, len(GAPS)-1)
    else:
        return min(streak, len(GAPS)-1)
    
    #call this function from_agent(agent) python executes this directly and returns policy fucntion that takes in two arguments policy(p1, p2)
def from_agent(agent):
    def policy(streak, grade):
        s = state_id(streak, grade)
        a = agent.act(s, greedy=True)
        return a
    return policy 
#making nested functions because willl be easier when calling evalute function because all the fucntions accept (streak, grade)
    
def evaluate(policy, env_factory, n=2000, seed=1):
    env = env_factory(seed)
    total= {
        "reviews":0.0,
        "retention":0.0,
        "exam_pass":0.0,
    }
    for i in range(n):
        env.reset()
        done = False
        while not done:
            a = policy(env.streak, env.grade)
            _, _, done, _ = env.step(a)
        for key, value in env.metrics().items():
            total[key]+=value
    return {key : value/n for key, value in total.items()}
        


    