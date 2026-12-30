import gc


def test_finished_exports_are_released(client, as_user, measure):
    from orderdesk.routes.exports import ExportJob

    def alive():
        gc.collect()
        return sum(isinstance(o, ExportJob) for o in gc.get_objects())

    before = alive()
    for _ in range(100):
        assert client.post("/exports/orders", headers=as_user(1, "clerk")).status_code == 200
    assert measure("ExportJob objects alive after 100 requests", alive() - before) == 0
