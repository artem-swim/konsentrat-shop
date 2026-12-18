from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

ROLES = {
    "Менеджер": ["bundle", "variant", "product"],      # цены и наличие, наборы
    "Контент-менеджер": ["category", "product", "variant", "bundle"],
}


class Command(BaseCommand):
    help = "Создаёт группы прав: Владелец (суперпользователь), Менеджер, Контент-менеджер."

    def handle(self, *args, **opts):
        for role, models_ in ROLES.items():
            group, _ = Group.objects.get_or_create(name=role)
            perms = Permission.objects.filter(
                content_type__app_label="catalog", content_type__model__in=models_)
            if role == "Менеджер":
                perms = perms.exclude(codename__startswith="delete")
            group.permissions.set(perms)
        self.stdout.write(self.style.SUCCESS("Роли созданы. Владелец = суперпользователь."))
