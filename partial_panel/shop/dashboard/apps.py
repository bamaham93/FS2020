import oscar.apps.dashboard.apps as apps


class DashboardConfig(apps.DashboardConfig):
    # Oscar finds everything under ``shop.dashboard`` through this app, so it
    # must be ours for the customized product editor to be used.
    name = "shop.dashboard"
