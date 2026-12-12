from nexus.cache import CommandCache

def test_cache_hit_and_normalization(tmp_path):
    cache = CommandCache(tmp_path / "commands.sqlite3")
    assert cache.get(" Turn On Light ") is None
    cache.put(" Turn On Light ", "light_on", "Light is on")
    assert cache.get("turn on light") == ("light_on", "Light is on")

def test_interaction_log(tmp_path):
    cache = CommandCache(tmp_path / "commands.sqlite3")
    cache.log("turn on light", "local-edge", "MISS", "success")
    assert cache.database.exists()
