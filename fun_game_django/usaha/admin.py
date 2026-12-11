from django.contrib import admin
from .models import Tarif, Produk, Pembelian, Transaksi, ItemTransaksi
@admin.register(Tarif)
class TarifAdmin(admin.ModelAdmin): list_display=('nama','kategori','harga','aktif'); list_editable=('harga','aktif')
@admin.register(Produk)
class ProdukAdmin(admin.ModelAdmin): list_display=('nama','satuan','harga_beli','harga_jual','stok','aktif'); list_editable=('harga_beli','harga_jual','aktif')
@admin.register(Pembelian)
class PembelianAdmin(admin.ModelAdmin): list_display=('produk','jumlah','harga_beli_satuan','total','supplier','dibuat_pada','dibuat_oleh'); readonly_fields=('total','dibuat_pada')
class ItemInline(admin.TabularInline): model=ItemTransaksi; extra=0; readonly_fields=('harga_satuan','subtotal')
@admin.register(Transaksi)
class TransaksiAdmin(admin.ModelAdmin): list_display=('dibuat_pada','pelanggan','telepon','total','dibayar','kasir'); inlines=[ItemInline]; readonly_fields=('total','dibayar','dibuat_pada')
