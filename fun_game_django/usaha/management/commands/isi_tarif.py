from django.core.management.base import BaseCommand
from usaha.models import Tarif
class Command(BaseCommand):
    help='Mengisi tarif awal FUN GAME'
    def handle(self,*args,**kwargs):
        data=[('Rental PS3','rental',5000),('Sewa PS3','sewa',40000),('Sewa TV','sewa',50000),('Sewa PS3 + TV','sewa',80000)]
        for nama,kategori,harga in data: Tarif.objects.update_or_create(nama=nama,defaults={'kategori':kategori,'harga':harga,'aktif':True})
        self.stdout.write(self.style.SUCCESS('Tarif FUN GAME berhasil disiapkan.'))
