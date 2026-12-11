from django import forms
from .models import Transaksi, Tarif, Produk
class TransaksiForm(forms.ModelForm):
    class Meta:
        model = Transaksi
        fields = ['jenis','tarif','produk','pelanggan','telepon','jumlah','dibayar','metode']
        widgets = {'jenis':forms.Select(attrs={'class':'form-control','id':'id_jenis'}),'tarif':forms.Select(attrs={'class':'form-control'}),'produk':forms.Select(attrs={'class':'form-control'}),'pelanggan':forms.TextInput(attrs={'class':'form-control','placeholder':'Nama pelanggan'}),'telepon':forms.TextInput(attrs={'class':'form-control','placeholder':'Nomor telepon'}),'jumlah':forms.NumberInput(attrs={'class':'form-control','min':1}),'dibayar':forms.NumberInput(attrs={'class':'form-control','min':0}),'metode':forms.Select(attrs={'class':'form-control'})}
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.fields['tarif'].queryset = Tarif.objects.filter(aktif=True)
        self.fields['produk'].queryset = Produk.objects.filter(aktif=True)
        self.fields['tarif'].required = False; self.fields['produk'].required = False
    def clean(self):
        data=super().clean(); jenis=data.get('jenis'); tele=data.get('telepon')
        if jenis in ('ps3','tv','combo') and not tele: self.add_error('telepon','Nomor telepon wajib untuk layanan sewa ini.')
        if jenis == 'warung' and not data.get('produk'): self.add_error('produk','Pilih barang warung.')
        if jenis != 'warung' and not data.get('tarif'): self.add_error('tarif','Pilih layanan dan tarif.')
        return data
