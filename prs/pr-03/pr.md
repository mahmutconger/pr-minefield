# Flag exports that went stale while running

If an order changes while an export is being built, the response now says so. The job listens for order.updated; its handler goes away together with the job.
