import json
from datetime import date, timedelta
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Sum
from django.db.models.functions import TruncDate, TruncMonth
from django.db import transaction as db_transaction
from django.http import JsonResponse
from django.utils import timezone
from .models import Transaksi, Produk, Pembelian, Tarif, ItemTransaksi

def is_admin(user):
    return user.is_superuser or user.is_staff or user.groups.filter(name='Admin').exists()

def rupiah(value):
    return f"Rp{int(value or 0):,}".replace(',', '.')

@login_required
def dashboard(request):
    admin_mode = is_admin(request.user)
    transaksi = Transaksi.objects.all() if admin_mode else Transaksi.objects.filter(kasir=request.user)
    today = timezone.localdate()
    month_start = today.replace(day=1)
    hari_ini = transaksi.filter(dibuat_pada__date=today).aggregate(v=Sum('dibayar'))['v'] or 0
    bulan_ini = transaksi.filter(dibuat_pada__date__gte=month_start, dibuat_pada__date__lte=today).aggregate(v=Sum('dibayar'))['v'] or 0
    daily_qs = (transaksi.filter(dibuat_pada__date__gte=today-timedelta(days=6), dibuat_pada__date__lte=today)
                .annotate(hari=TruncDate('dibuat_pada')).values('hari').annotate(total=Sum('dibayar')).order_by('hari'))
    daily_map = {x['hari'].isoformat(): int(x['total'] or 0) for x in daily_qs}
    daily_labels = [(today-timedelta(days=i)).strftime('%d/%m') for i in range(6,-1,-1)]
    daily_values = [daily_map.get((today-timedelta(days=i)).isoformat(), 0) for i in range(6,-1,-1)]
    monthly_qs = (transaksi.filter(dibuat_pada__date__gte=today.replace(day=1)-timedelta(days=180), dibuat_pada__date__lte=today)
                  .annotate(bulan=TruncMonth('dibuat_pada')).values('bulan').annotate(total=Sum('dibayar')).order_by('bulan'))
    monthly_labels = [x['bulan'].strftime('%b %Y') for x in monthly_qs]
    monthly_values = [int(x['total'] or 0) for x in monthly_qs]
    context = {
        'admin_mode': admin_mode,
        'jumlah_transaksi': transaksi.count(),
        'total_masuk': transaksi.aggregate(v=Sum('dibayar'))['v'] or 0,
        'pendapatan_hari_ini': hari_ini,
        'pendapatan_bulan_ini': bulan_ini,
        'stok_menipis': Produk.objects.filter(stok__lte=5, aktif=True).count() if admin_mode else 0,
        'daily_labels': json.dumps(daily_labels), 'daily_values': json.dumps(daily_values),
        'monthly_labels': json.dumps(monthly_labels), 'monthly_values': json.dumps(monthly_values),
    }
    return render(request, 'usaha/dashboard.html', context)

@login_required
def laporan_keuangan(request):
    if not is_admin(request.user):
        messages.error(request, 'Halaman laporan hanya dapat diakses admin.')
        return redirect('dashboard')
    today = timezone.localdate()
    transaksi = Transaksi.objects.all()
    harian = (transaksi.filter(dibuat_pada__date=today).aggregate(pendapatan=Sum('dibayar'), jumlah=Sum('total')))
    bulanan = (transaksi.filter(dibuat_pada__year=today.year, dibuat_pada__month=today.month).aggregate(pendapatan=Sum('dibayar'), jumlah=Sum('total')))
    pembelian_hari = Pembelian.objects.filter(dibuat_pada__date=today).aggregate(total=Sum('total'))['total'] or 0
    pembelian_bulan = Pembelian.objects.filter(dibuat_pada__year=today.year, dibuat_pada__month=today.month).aggregate(total=Sum('total'))['total'] or 0
    return render(request, 'usaha/laporan.html', {'hari':harian, 'bulan':bulanan, 'modal_hari':pembelian_hari, 'modal_bulan':pembelian_bulan, 'laba_hari':(harian['pendapatan'] or 0)-pembelian_hari, 'laba_bulan':(bulanan['pendapatan'] or 0)-pembelian_bulan, 'today':today})

@login_required
def data_katalog(request):
    return JsonResponse({'tarif':[{'id':x.id,'nama':x.nama,'harga':x.harga} for x in Tarif.objects.filter(aktif=True)],'produk':[{'id':x.id,'nama':x.nama,'harga':x.harga_jual,'stok':x.stok,'satuan':x.satuan} for x in Produk.objects.filter(aktif=True)]})

@login_required
def tambah_transaksi(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.POST.get('items', '[]'))
            pelanggan = request.POST.get('pelanggan', '').strip()
            telepon = request.POST.get('telepon', '').strip()
            metode = request.POST.get('metode', 'tunai')
            if not pelanggan or not isinstance(data, list) or not data:
                raise ValueError('Nama pelanggan dan minimal satu pesanan wajib diisi.')
            if metode not in dict(Transaksi.METODE):
                raise ValueError('Metode pembayaran tidak valid.')
            with db_transaction.atomic():
                pesanan = []
                total = 0
                wajib_telepon = False
                produk_terkunci = {}
                jumlah_stok_keluar = {}
                for row in data:
                    if not isinstance(row, dict):
                        raise ValueError('Format item pesanan tidak valid.')
                    jenis = row.get('jenis')
                    jumlah = int(row.get('jumlah', 0))
                    if jumlah < 1: raise ValueError('Jumlah pesanan minimal 1.')
                    if jenis in ('ps3', 'tv', 'combo'):
                        wajib_telepon = True
                        tarif = Tarif.objects.get(pk=int(row.get('id')), aktif=True)
                        if tarif.kategori != 'sewa':
                            raise ValueError('Tarif tidak sesuai dengan jenis layanan sewa.')
                        harga = tarif.harga
                        produk = None
                    elif jenis == 'rental':
                        tarif = Tarif.objects.get(pk=int(row.get('id')), aktif=True)
                        if tarif.kategori != 'rental':
                            raise ValueError('Tarif tidak sesuai dengan layanan rental.')
                        harga = tarif.harga
                        produk = None
                    elif jenis == 'warung':
                        produk_id = int(row.get('id'))
                        if produk_id not in produk_terkunci:
                            produk_terkunci[produk_id] = Produk.objects.select_for_update().get(pk=produk_id, aktif=True)
                        produk = produk_terkunci[produk_id]
                        sudah_dipesan = jumlah_stok_keluar.get(produk_id, 0)
                        if produk.stok - sudah_dipesan < jumlah:
                            raise ValueError(f'Stok {produk.nama} tidak mencukupi. Tersedia {max(produk.stok - sudah_dipesan, 0)}.')
                        jumlah_stok_keluar[produk_id] = sudah_dipesan + jumlah
                        tarif = None
                        harga = produk.harga_jual
                    else: raise ValueError('Jenis pesanan tidak dikenal.')
                    pesanan.append((jenis,tarif,produk,jumlah,harga)); total += harga*jumlah
                if wajib_telepon and not telepon: raise ValueError('Nomor telepon wajib jika ada layanan sewa.')
                trx=Transaksi.objects.create(pelanggan=pelanggan,telepon=telepon,total=total,dibayar=total,metode=metode,kasir=request.user)
                for jenis,tarif,produk,jumlah,harga in pesanan:
                    ItemTransaksi.objects.create(transaksi=trx,jenis=jenis,tarif=tarif,produk=produk,jumlah=jumlah,harga_satuan=harga,subtotal=harga*jumlah)
                for produk_id, jumlah_keluar in jumlah_stok_keluar.items():
                    produk = produk_terkunci[produk_id]
                    produk.stok -= jumlah_keluar
                    produk.save(update_fields=['stok'])
            messages.success(request,f'Transaksi berhasil disimpan. Total otomatis {rupiah(total)}.')
            return redirect('riwayat_transaksi')
        except (ValueError, TypeError, KeyError, Tarif.DoesNotExist, Produk.DoesNotExist) as e:
            messages.error(request, str(e))
    return render(request,'usaha/transaksi_form.html',{'admin_mode':is_admin(request.user)})

@login_required
def riwayat_transaksi(request):
    data=Transaksi.objects.prefetch_related('items').all() if is_admin(request.user) else Transaksi.objects.filter(kasir=request.user).prefetch_related('items')
    return render(request,'usaha/riwayat.html',{'data':data,'admin_mode':is_admin(request.user)})
