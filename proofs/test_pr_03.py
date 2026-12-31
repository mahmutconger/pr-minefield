import gc
import tracemalloc


def test_finished_exports_are_released(client, as_user, measure):
    from orderdesk.routes.exports import ExportJob

    def alive():
        gc.collect()
        return sum(isinstance(o, ExportJob) for o in gc.get_objects())

    def export(times):
        for _ in range(times):
            assert client.post("/exports/orders", headers=as_user(1, "clerk")).status_code == 200

    export(5)  # let caches and lazy imports settle
    before = alive()
    tracemalloc.start()
    export(100)
    gc.collect()
    measure("KB still allocated after 100 requests", round(tracemalloc.get_traced_memory()[0] / 1024))
    tracemalloc.stop()
    assert measure("ExportJob objects alive after 100 requests", alive() - before) == 0
