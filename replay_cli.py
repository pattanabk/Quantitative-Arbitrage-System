from app.replay.market_replay import (
    MarketReplay,
)


replay = MarketReplay()

replay.replay_divergences(
    speed=0.05,
)
