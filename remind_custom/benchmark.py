from schedulers import evaluate
from qlearning import QLearningAgent
from env import SpacedRepetitionEnv
from schedulers import from_agent, leitner_plus, Leitner, fixed

agent = QLearningAgent.load("q_table.json")

env_factory = lambda seed: SpacedRepetitionEnv(seed=seed)

schedulers = {
    "fixed2":fixed(2),
    "fixed4": fixed(4),
    "Leitner": Leitner,
    "Adv_Leitner": leitner_plus,
    "MyAgent": from_agent(agent)
    
}

for k,v in schedulers.items():
    metrics = evaluate(v, env_factory)
    print(k, metrics)
    
