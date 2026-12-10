from stablesfx_engine.instance import InstanceLock, lock_held


def test_lock_held_tracks_the_instance_lock(tmp_path):
    path = tmp_path / "engine.lock"
    assert not lock_held(path)
    owner = InstanceLock(path)
    assert owner.acquire()
    try:
        assert lock_held(path)
        assert lock_held(path)  # probing must not take or break the lock
    finally:
        owner.release()
    assert not lock_held(path)
