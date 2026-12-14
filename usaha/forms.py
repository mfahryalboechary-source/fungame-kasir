from django import forms

from .models import Produk, Tarif


class TransaksiForm(forms.Form):
    """Form header transaksi; rincian pesanan dikirim terpisah sebagai daftar item."""
    pelanggan = forms.CharField(max_length=120, label='Nama pelanggan')
    telepon = forms.CharField(max_length=30, required=False, label='Nomor telepon')
    metode = forms.ChoiceField(choices=(('tunai', 'Tunai'), ('transfer', 'Transfer')), label='Metode pembayaran')
    tarif = forms.ModelChoiceField(queryset=Tarif.objects.none(), required=False, label='Tarif')
    produk = forms.ModelChoiceField(queryset=Produk.objects.none(), required=False, label='Produk warung')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tarif'].queryset = Tarif.objects.filter(aktif=True)
        self.fields['produk'].queryset = Produk.objects.filter(aktif=True)
