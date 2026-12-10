from django.contrib import admin
from .models import Route, Stop, Fare

# Register your models here.
class RoutesAdmin(admin.ModelAdmin):
    pass

class StopsAdmin(admin.ModelAdmin):
    pass    

class FaresAdmin(admin.ModelAdmin):
    pass

admin.site.register(Route, RoutesAdmin)
admin.site.register(Stop, StopsAdmin)
admin.site.register(Fare, FaresAdmin)