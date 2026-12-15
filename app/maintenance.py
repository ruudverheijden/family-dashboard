"""Coordinate database replacement with HTTP requests and background work."""

import asyncio
from contextlib import asynccontextmanager

from .security import is_backup_upload


class Maintenance:
    def __init__(self):
        self.condition = asyncio.Condition()
        self.active = 0
        self.waiting = 0
        self.exclusive = False

    @asynccontextmanager
    async def operation(self, exclusive=False):
        async with self.condition:
            if exclusive:
                self.waiting += 1
                try:
                    await self.condition.wait_for(lambda: not self.exclusive and self.active == 0)
                    self.exclusive = True
                finally:
                    self.waiting -= 1
                    self.condition.notify_all()
            else:
                await self.condition.wait_for(lambda: not self.exclusive and self.waiting == 0)
                self.active += 1
        try:
            yield
        finally:
            async with self.condition:
                if exclusive:
                    self.exclusive = False
                else:
                    self.active -= 1
                self.condition.notify_all()


class MaintenanceMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or is_backup_upload(scope):
            await self.app(scope, receive, send)
            return
        runtime = scope["app"].state.runtime
        async with runtime.maintenance.operation():
            await self.app(scope, receive, send)


async def complete_thread(function, *args):
    """Keep the maintenance gate held until a cancelled worker actually finishes."""
    task = asyncio.create_task(asyncio.to_thread(function, *args))
    try:
        return await asyncio.shield(task)
    except asyncio.CancelledError:
        await task
        raise
