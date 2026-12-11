from django.db import models, transaction as db_transaction
from django.conf import settings

class Tarif(models.Model):
    KATEGORI = [('rental','Rental per jam'),('sewa','Paket sewa')]
    nama = models.CharField(max_length=100, unique=True)
    kategori = models.CharField(max_length=20, choices=KATEGORI)
    harga = models.PositiveIntegerField(default=0)
    aktif = models.BooleanField(default=True)
    def __str__(self): return f'{self.nama} - Rp{self.harga:,}'.replace(',', '.')

class Produk(models.Model):
    nama = models.CharField(max_length=120, unique=True)
    satuan = models.CharField(max_length=30, default='pcs')
    harga_beli = models.PositiveIntegerField(default=0)
    harga_jual = models.PositiveIntegerField(default=0)
    stok = models.IntegerField(default=0)
    aktif = models.BooleanField(default=True)
    def __str__(self): return self.nama

class Pembelian(models.Model):
    produk = models.ForeignKey(Produk, on_delete=models.PROTECT)
    jumlah = models.PositiveIntegerField()
    harga_beli_satuan = models.PositiveIntegerField()
    total = models.PositiveIntegerField()
    supplier = models.CharField(max_length=120, blank=True)
    dibuat_pada = models.DateTimeField(auto_now_add=True)
    dibuat_oleh = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    def save(self, *args, **kwargs):
        if not self.pk:
            self.total = self.jumlah * self.harga_beli_satuan
            self.produk.stok += self.jumlah
            self.produk.harga_beli = self.harga_beli_satuan
            self.produk.save(update_fields=['stok','harga_beli'])
        super().save(*args, **kwargs)

class Transaksi(models.Model):
    METODE = [('tunai','Tunai'),('transfer','Transfer')]
    pelanggan = models.CharField(max_length=120)
    telepon = models.CharField(max_length=30, blank=True)
    total = models.PositiveIntegerField(default=0)
    dibayar = models.PositiveIntegerField(default=0)
    metode = models.CharField(max_length=20, choices=METODE, default='tunai')
    dibuat_pada = models.DateTimeField(auto_now_add=True)
    kasir = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    def __str__(self): return f'Transaksi #{self.pk} - {self.pelanggan}'

class ItemTransaksi(models.Model):
    JENIS = [('rental','Rental PS3 per jam'),('ps3','Sewa PS3'),('tv','Sewa TV'),('combo','Sewa PS3 + TV'),('warung','Produk warung')]
    transaksi = models.ForeignKey(Transaksi, related_name='items', on_delete=models.CASCADE)
    jenis = models.CharField(max_length=20, choices=JENIS)
    tarif = models.ForeignKey(Tarif, null=True, blank=True, on_delete=models.PROTECT)
    produk = models.ForeignKey(Produk, null=True, blank=True, on_delete=models.PROTECT)
    jumlah = models.PositiveIntegerField(default=1)
    harga_satuan = models.PositiveIntegerField(default=0)
    subtotal = models.PositiveIntegerField(default=0)
    def __str__(self): return f'{self.get_jenis_display()} x {self.jumlah}'
