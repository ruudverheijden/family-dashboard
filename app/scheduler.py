"""Independent periodic jobs. One upstream delay must not stall the other jobs."""

import asyncio

from .integrations.caldav import CALENDAR_SYNC_INTERVAL
from .integrations.common import log_failure
from .maintenance import complete_thread
from .services import backups
from .services.planner import catch_up


async def repeat(job, interval=CALENDAR_SYNC_INTERVAL):
    while True:
        try:
            await complete_thread(job)
        except Exception as error:
            log_failure("Background job", error)
        await asyncio.sleep(interval)


def start(runtime):
    def planner():
        with runtime.database.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            catch_up(db)

    async def guarded(job, interval=CALENDAR_SYNC_INTERVAL):
        async def run():
            async with runtime.maintenance.operation():
                await complete_thread(job)

        while True:
            try:
                await run()
            except Exception as error:
                log_failure("Background job", error)
            await asyncio.sleep(interval)

    def daily_backup():
        try:
            backups.daily(runtime)
            runtime.backup_error = None
        except Exception as error:
            runtime.backup_error = "Back-up mislukt. Controleer vrije ruimte en schrijfrechten."
            log_failure("Daily backup", error)

    return [asyncio.create_task(guarded(daily_backup, 60))] + [
        asyncio.create_task(guarded(job))
        for job in (planner, runtime.calendars.sync, runtime.photos.sync, runtime.contacts.sync)
    ]


async def stop(tasks):
    for task in tasks:
        task.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
