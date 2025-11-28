from django.db import models
from django.core.validators import MinValueValidator

class Sellador(models.Model):
    nombre = models.CharField(max_length=100)
    foto_sellador = models.ImageField(upload_to='img_selladores/', blank=True, null=True)
    descripcion = models.CharField(max_length=250)
    precio = models.DecimalField(max_digits=20, decimal_places=2)
    stock = models.IntegerField()

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Sellador"
        verbose_name_plural = "Selladores"

class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    foto_producto = models.ImageField(upload_to='img_productos/', blank=True, null=True)
    descripcion = models.CharField(max_length=250)
    precio = models.DecimalField(max_digits=20, decimal_places=2)
    stock = models.IntegerField()

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"

class Pintura(models.Model):
    nombre = models.CharField(max_length=100)
    foto_pintura = models.ImageField(upload_to='img_pinturas/', blank=True, null=True)
    descripcion = models.CharField(max_length=250)
    precio = models.DecimalField(max_digits=20, decimal_places=2)
    stock = models.IntegerField()

    def __str__(self):
        return self.nombre

    class Meta:
        verbose_name = "Pintura"
        verbose_name_plural = "Pinturas"
        

class Personalizado(models.Model):
    pintura = models.ForeignKey(Pintura, on_delete=models.CASCADE, related_name='personalizados')
    color = models.CharField(max_length=50)  # Ej: "#FF0088" o "Rosa Neón"
    usuario = models.ForeignKey('Usuario', on_delete=models.CASCADE, null=True, blank=True)
    def __str__(self):
        return f"{self.pintura.nombre} - {self.color}"

    class Meta:
        verbose_name = "Personalizado"
        verbose_name_plural = "Personalizados"
        ordering = ['-id']

class Inspiracion(models.Model):
    imagen = models.ImageField(upload_to='inspiracion/')
    
    def __str__(self):
        return f"Imagen {self.id}"

    class Meta:
        ordering = ['-id']

class Usuario(models.Model):
    nombre = models.CharField(max_length=50)
    apellido = models.CharField(max_length=50)
    email = models.EmailField(max_length=100)
    telefono = models.CharField(max_length=15)
    contraseña = models.CharField(max_length=30)
    pais = models.CharField(max_length=30, choices=[
        ('MEXICO', 'Mexico'),
        ('ESTADOS UNIDOS', 'Estados Unidos'),
        ('GUATEMALA', 'Guatemala'),
        ('EL SALVADOR', 'El Salvador'),
        ('HONDURAS', 'Honduras'),
        ('COSTA RICA', 'Costa Rica'),
        ('PANAMA', 'Panama'),
    ])
    estado = models.CharField(max_length=50)
    ciudad = models.CharField(max_length=50)
    codigo_postal = models.CharField(max_length=10)
    calle = models.CharField(max_length=50)
    num_domicilio = models.CharField(max_length=10)
    detalles = models.CharField(max_length=250, default='INFORMACION DEL DOMICILIO')

    def __str__(self):
        return f"{self.nombre} - {self.apellido}"

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"

########
# ==================== ITEM DEL CARRITO (CORREGIDO) ====================
class ItemCarrito(models.Model):
    usuario = models.ForeignKey('Usuario', on_delete=models.CASCADE, related_name='items_carrito')
    
    # PRODUCTOS
    productos = models.ManyToManyField('Producto', related_name='items_carrito', blank=True)
    cantidad_productos = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])
    
    # SELLADORES
    selladores = models.ManyToManyField('Sellador', related_name='items_carrito', blank=True)
    cantidad_selladores = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])
    
    # PERSONALIZADOS
    personalizados = models.ManyToManyField('Personalizado', related_name='items_carrito', blank=True)
    cantidad_personalizados = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0)])

    def __str__(self):
        return f"Items de {self.usuario}"

    class Meta:
        verbose_name = "Item del Carrito"
        verbose_name_plural = "Items del Carrito"


# ==================== CARRITO (CORREGIDO) ====================
class Carrito(models.Model):
    usuario = models.OneToOneField(
        'Usuario', 
        on_delete=models.CASCADE, 
        related_name='carrito'  # ← ahora cada usuario tiene solo UN carrito
    )
    items = models.ForeignKey(
        ItemCarrito, 
        on_delete=models.CASCADE, 
        related_name='carrito', 
        null=True, 
        blank=True
    )
    subtotal = models.DecimalField(max_digits=20, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Carrito de {self.usuario} - ${self.subtotal}"

    class Meta:
        verbose_name = "Carrito"
        verbose_name_plural = "Carritos"


# ==================== PEDIDO (CORREGIDO Y SEGURO) ====================
class Pedido(models.Model):
    METODOS_PAGO = [
        ('TARJETA', 'Tarjeta'),
        ('MERCADO_PAGO', 'Mercado Pago'),
        ('OXXO', 'Oxxo'),
    ]

    usuario = models.ForeignKey('Usuario', on_delete=models.CASCADE, related_name='pedidos')
    carrito = models.OneToOneField(Carrito, on_delete=models.CASCADE, related_name='pedido')
    
    metodo_pago = models.CharField(max_length=30, choices=METODOS_PAGO)
    subtotal = models.DecimalField(max_digits=20, decimal_places=2)
    total = models.DecimalField(max_digits=20, decimal_places=2)
    
    fecha = models.DateTimeField(auto_now_add=True)
    
    # Campos opcionales de pago (solo si eliges tarjeta)
    numero_tarjeta = models.CharField(max_length=19, blank=True, null=True, help_text="Solo últimos 4 dígitos por seguridad")
    clabe = models.CharField(max_length=18, blank=True, null=True)
    fecha_vencimiento = models.CharField(max_length=5, blank=True, null=True, help_text="MM/AA")
    
    fecha_llegada = models.DateField(null=True, blank=True)
    fecha_vencimiento_pago = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"Pedido de {self.usuario} - ${self.total}"

    class Meta:
        verbose_name = "Pedido"
        verbose_name_plural = "Pedidos"
        ordering = ['-fecha']

class Color(models.Model):
    codigo = models.CharField(max_length=50)
    descripcion = models.CharField(max_length=250)
    tipo = models.CharField(max_length=30, choices=[
        ('CALIDOS', 'Calidos'),
        ('FRIOS', 'Frios'),
        ('GRISES', 'Grises'),
        ('PASTELES', 'Pasteles'),
        ('VIVOS', 'Vivos'),
    ])
    popularidad = models.IntegerField()

    def __str__(self):
        return f"{self.codigo}"

    class Meta:
        verbose_name = "Color"
        verbose_name_plural = "Colores"
