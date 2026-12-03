from collections import namedtuple

Player = namedtuple("Player", ["name", "score"])

players = [
    Player("Arun", 85),
    Player("Meera", 95),
    Player("John", 78),
    Player("Anu", 90)
]

print(players)

leaderboard = sorted(players, key=lambda player: player.score, reverse=True)

print("Leaderboard:")

for rank, player in enumerate(leaderboard, start=1):
    print(f"{rank}. {player.name} - {player.score}")