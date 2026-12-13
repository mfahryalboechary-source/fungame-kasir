
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from usaha import views

urlpatterns = [
    path('admin/', admin.site.urls),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    path('', views.dashboard, name='dashboard'),

    path(
        'transaksi/tambah/',
        views.tambah_transaksi,
        name='tambah_transaksi'
    ),

    path(
        'transaksi/katalog/',
        views.data_katalog,
        name='data_katalog'
    ),

    path(
        'transaksi/',
        views.riwayat_transaksi,
        name='riwayat_transaksi'
    ),

    path(
        'laporan/',
        views.laporan_keuangan,
        name='laporan_keuangan'
    ),
]
