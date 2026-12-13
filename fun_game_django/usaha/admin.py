
from django.contrib import admin
from .models import ItemTransaksi, Pembelian, Produk, Tarif, Transaksi


# Konfigurasi tampilan Django Admin
admin.site.site_header = 'FUN GAME | Panel Administrasi'
admin.site.site_title = 'FUN GAME Admin'
admin.site.index_title = 'Pengelolaan Rental PS3 & Warung'


# ==============================
# ADMIN TARIF
# ==============================
@admin.register(Tarif)
class TarifAdmin(admin.ModelAdmin):
    list_display = ('nama', 'kategori', 'harga_rupiah', 'aktif')
    list_filter = ('kategori', 'aktif')
    search_fields = ('nama',)
    list_editable = ('aktif',)
    ordering = ('kategori', 'nama')

    @admin.display(description='Harga', ordering='harga')
    def harga_rupiah(self, obj):
        return f'Rp{obj.harga:,}'.replace(',', '.')


# ==============================
# ADMIN PRODUK
# ==============================
@admin.register(Produk)
class ProdukAdmin(admin.ModelAdmin):
    list_display = (
        'nama',
        'satuan',
        'harga_beli_rupiah',
        'harga_jual_rupiah',
        'stok',
        'aktif'
    )
    list_filter = ('aktif', 'satuan')
    search_fields = ('nama',)
    list_editable = ('aktif',)
    ordering = ('nama',)

    @admin.display(description='Harga beli', ordering='harga_beli')
    def harga_beli_rupiah(self, obj):
        return f'Rp{obj.harga_beli:,}'.replace(',', '.')

    @admin.display(description='Harga jual', ordering='harga_jual')
    def harga_jual_rupiah(self, obj):
        return f'Rp{obj.harga_jual:,}'.replace(',', '.')


# ==============================
# ADMIN PEMBELIAN
# ==============================
@admin.register(Pembelian)
class PembelianAdmin(admin.ModelAdmin):
    list_display = (
        'produk',
        'jumlah',
        'harga_beli_satuan',
        'total_rupiah',
        'supplier',
        'dibuat_pada',
        'dibuat_oleh'
    )
    list_filter = ('dibuat_pada',)
    search_fields = (
        'produk__nama',
        'supplier',
        'dibuat_oleh__username'
    )
    readonly_fields = (
        'total',
        'dibuat_pada',
        'dibuat_oleh'
    )
    date_hierarchy = 'dibuat_pada'
    ordering = ('-dibuat_pada',)

    @admin.display(description='Total', ordering='total')
    def total_rupiah(self, obj):
        return f'Rp{obj.total:,}'.replace(',', '.')

    def save_model(self, request, obj, form, change):
        if not change and not obj.dibuat_oleh_id:
            obj.dibuat_oleh = request.user
        super().save_model(request, obj, form, change)


# ==============================
# INLINE ITEM TRANSAKSI
# ==============================
class ItemInline(admin.TabularInline):
    model = ItemTransaksi
    extra = 0
    can_delete = False
    fields = (
        'jenis',
        'tarif',
        'produk',
        'jumlah',
        'harga_satuan',
        'subtotal'
    )
    readonly_fields = (
        'jenis',
        'tarif',
        'produk',
        'jumlah',
        'harga_satuan',
        'subtotal'
    )

    def has_add_permission(self, request, obj=None):
        return False


# ==============================
# ADMIN TRANSAKSI
# ==============================
@admin.register(Transaksi)
class TransaksiAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'dibuat_pada',
        'pelanggan',
        'telepon',
        'total_rupiah',
        'dibayar_rupiah',
        'metode',
        'kasir'
    )
    list_filter = ('metode', 'dibuat_pada')
    search_fields = (
        'pelanggan',
        'telepon',
        'kasir__username'
    )
    readonly_fields = (
        'pelanggan',
        'telepon',
        'total',
        'dibayar',
        'metode',
        'dibuat_pada',
        'kasir'
    )
    inlines = (ItemInline,)
    date_hierarchy = 'dibuat_pada'
    ordering = ('-dibuat_pada',)

    @admin.display(description='Total', ordering='total')
    def total_rupiah(self, obj):
        return f'Rp{obj.total:,}'.replace(',', '.')

    @admin.display(description='Dibayar', ordering='dibayar')
    def dibayar_rupiah(self, obj):
        return f'Rp{obj.dibayar:,}'.replace(',', '.')

    def has_add_permission(self, request):
        # Transaksi dibuat melalui halaman kasir.
        return False

    def has_delete_permission(self, request, obj=None):
        return False
