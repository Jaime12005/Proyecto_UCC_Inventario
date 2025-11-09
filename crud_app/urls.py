from django.urls import path
from . import views

urlpatterns = [
    # Home (redirección al listado de productos)
    path('', views.product_list, name='home'),
    
    # autenticación
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('registrarse/', views.register_user, name='register'),


    # Productos
    path('productos/', views.product_list, name='product_list'),
    path('productos/nuevo/', views.product_create, name='product_create'),
    path('productos/editar/<int:pk>/', views.product_update, name='product_update'),
    path('productos/eliminar/<int:pk>/', views.product_delete, name='product_delete'),

    # Categorías
    path('categorias/', views.category_list, name='category_list'),
    path('categorias/nueva/', views.category_create, name='category_create'),
    path('categorias/editar/<int:pk>/', views.category_update, name='category_update'),
    path('categorias/eliminar/<int:pk>/', views.category_delete, name='category_delete'),

    # Reportes
    path('reportes/', views.product_report, name='product_report'),
    path('reportes/grafico/', views.product_dashboard, name='product_dashboard'),

]
