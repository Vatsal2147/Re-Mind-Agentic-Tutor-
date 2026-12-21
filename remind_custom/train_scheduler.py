from env import SpacedRepetitionEnv, N_ACTIONS, N_STATES
from qlearning import QLearningAgent, train

env = SpacedRepetitionEnv(seed = 1)

agent = QLearningAgent(N_STATES, N_ACTIONS, seed=1)

history = train(env, agent, episodes = 40000, log_every=5000)

print(env.metrics())
print(agent.q)

agent.save("q_table.json")

