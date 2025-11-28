from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Color, Pedido, Usuario, Personalizado, Pintura, Producto, Sellador, Inspiracion, Carrito, ItemCarrito, Pedido 
from django.http import HttpResponse # Importa HttpResponse para casos de depuración o confirmación simple
from django.views.decorators.http import require_POST
from django.contrib.auth import authenticate, logout, login as auth_login
from django.contrib import messages
from functools import wraps
# Create your views here.
def index_colormania(request):
    """
    Vista para la página de inicio del sistema.
    """
    return render(request, 'colormania/index.html')

def login_usuario(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        try:
            usuario = Usuario.objects.get(email=email)
            if usuario.contraseña == password:  # (sé que no está hasheada, pero funciona)
                
                # AQUÍ ESTÁ LA MAGIA: creamos la sesión manualmente
                request.session['usuario_id'] = usuario.id
                request.session['usuario_nombre'] = usuario.nombre
                request.session['usuario_email'] = usuario.email
                request.session['esta_logueado'] = True  # ← bandera infalible

                messages.success(request, f'¡Bienvenido, {usuario.nombre}!')
                return redirect('index_colormania')
            else:
                messages.error(request, 'Contraseña incorrecta.')
        except Usuario.DoesNotExist:
            messages.error(request, 'Este email no está registrado.')

    return render(request, 'colormania/login_usuario.html')

def login_admin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff: 
            auth_login(request, user)
            messages.success(request, f'¡Bienvenido, administrador {user.username}!')
            return redirect('index_admin')  # ¡AQUÍ ESTÁ LA CORRECCIÓN!
            # o 'index_admin' si prefieres ese nombre
        else:
            messages.error(request, 'Usuario o contraseña de administrador incorrectos.')

    return render(request, 'colormania/login_admin.html')




def registro(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        apellido = request.POST.get('apellido')
        email = request.POST.get('email')
        telefono = request.POST.get('telefono')
        contraseña = request.POST.get('contraseña')
        confirmar_contraseña = request.POST.get('confirmar_contraseña')
        pais = request.POST.get('pais')
        estado = request.POST.get('estado')
        ciudad = request.POST.get('ciudad')
        codigo_postal = request.POST.get('codigo_postal')
        calle = request.POST.get('calle')
        num_domicilio = request.POST.get('num_domicilio')
        detalles = request.POST.get('detalles', 'INFORMACION DEL DOMICILIO') # Usa el default si no se envía

        # Validaciones
        if contraseña != confirmar_contraseña:
            messages.error(request, 'Las contraseñas no coinciden. Por favor, inténtalo de nuevo.')
            return render(request, 'colormania/registro.html') # Vuelve a renderizar con el mensaje

        if Usuario.objects.filter(email=email).exists():
            messages.error(request, 'Este email ya está registrado. ¿Ya tienes una cuenta?')
            return render(request, 'colormania/registro.html')

        try:
            nuevo_usuario = Usuario.objects.create(
                nombre=nombre,
                apellido=apellido,
                email=email,
                telefono=telefono,
                contraseña=contraseña, # RECUERDA: EN PRODUCCIÓN, DEBES HASHEAR LAS CONTRASEÑAS
                pais=pais,
                estado=estado,
                ciudad=ciudad,
                codigo_postal=codigo_postal,
                calle=calle,
                num_domicilio=num_domicilio,
                detalles=detalles
            )
            messages.success(request, f'¡Bienvenido/a {nombre}! Tu cuenta ha sido creada exitosamente. Ahora puedes iniciar sesión.')
            return redirect('login_usuario') # Redirige al login después de un registro exitoso
        except Exception as e:
            messages.error(request, f'Ocurrió un error al intentar registrarte: {e}')

    return render(request, 'colormania/registro.html')

def index(request):
    return render(request, 'colormania/index.html')

def lista_usuarios(request):
    usuarios = Usuario.objects.all().order_by('-id')
    
    paises_choices = Usuario._meta.get_field('pais').choices
    
    return render(request, 'colormania/admin/usuarios.html', {
        'usuarios': usuarios,
        'paises_choices': paises_choices  
    })


def index_admin(request):
    return render(request, 'colormania/admin/index_admin.html')  

def admin_pinturas(request):
    pinturas = Pintura.objects.all().order_by('-id')
    return render(request, 'colormania/admin/admin_pinturas.html', {
        'pinturas': pinturas
    })

def admin_productos(request):
    productos = Producto.objects.all().order_by('-id')
    return render(request, 'colormania/admin/admin_productos.html', {
        'productos': productos
    })

def admin_selladores(request):
    selladores = Sellador.objects.all().order_by('-id')
    return render(request, 'colormania/admin/admin_selladores.html', {
        'selladores': selladores
    })

def admin_colores(request):
    categorias = ['CALIDOS', 'FRIOS', 'VIVOS', 'PASTELES', 'GRISES']
    borrados_total = 0
    colores = Color.objects.all().order_by('id')

    for categoria in categorias:
        # Todos los colores de esta categoría, ordenados por popularidad (de mayor a menor)
        colores_ordenados = list(Color.objects.filter(tipo=categoria).order_by('-popularidad'))

        if len(colores_ordenados) > 15:
            # Guardamos los que van a ser eliminados (del puesto 16 en adelante)
            a_eliminar = colores_ordenados[15:]
            cantidad = len(a_eliminar)
            borrados_total += cantidad

            # Los eliminamos de la base de datos
            for color in a_eliminar:
                color.delete()

            # Mensaje bonito
            messages.warning(request, 
                f"Se eliminaron {cantidad} color(es) menos populares de <strong>{categoria}</strong> → solo quedan los 15 mejores")

    # Ahora cargamos los que SÍ deben mostrarse (máximo 15 por categoría)
    context = {
        'colores_calidos': Color.objects.filter(tipo='CALIDOS').order_by('-popularidad')[:15],
        'colores_frios': Color.objects.filter(tipo='FRIOS').order_by('-popularidad')[:15],
        'colores_vivos': Color.objects.filter(tipo='VIVOS').order_by('-popularidad')[:15],
        'colores_pasteles': Color.objects.filter(tipo='PASTELES').order_by('-popularidad')[:15],
        'colores_grises': Color.objects.filter(tipo='GRISES').order_by('-popularidad')[:15],
        'colores': colores,
    }

    # Mensaje final si se hizo limpieza
    if borrados_total > 0:
        messages.success(request, f"Limpieza completada: se eliminaron {borrados_total} colores en total. ¡Solo quedan los mejores!")

    return render(request, 'colormania/admin/admin_colores.html', context)

# Cerrar sesión del admin
def logout_admin(request):
    logout(request)
    messages.success(request, "¡Sesión de administrador cerrada!")
    return redirect('index_colormania')

def logout_usuario(request):
    try:
        del request.session['usuario_id']
        del request.session['usuario_nombre']
        del request.session['esta_logueado']
    except:
        pass
    messages.success(request, "¡Sesión cerrada correctamente!")
    return redirect('index_colormania')

def ver_pinturas(request):
    pinturas = Pintura.objects.all()  # Cambia por tu modelo de selladores cuando lo tengas
    return render(request, 'colormania/user/ver_pinturas.html', {'pinturas': pinturas})

def ver_selladores(request):
    selladores = Sellador.objects.all()  # Cambia por tu modelo de selladores cuando lo tengas
    return render(request, 'colormania/user/ver_selladores.html', {'selladores': selladores})

def ver_productos(request):
    productos = Producto.objects.all()  # Cambia por tu modelo real cuando lo tengas
    return render(request, 'colormania/user/ver_productos.html', {'productos': productos})

def frios(request):
    colores_frios = Color.objects.filter(tipo='FRIOS').order_by('-popularidad')
    return render(request, 'colormania/user/colores/frios.html', {'colores_frios': colores_frios})

def calidos(request):
    colores_calidos = Color.objects.filter(tipo='CALIDOS').order_by('-popularidad')
    return render(request, 'colormania/user/colores/calidos.html', {'colores_calidos': colores_calidos})

def vivos(request):
    colores_vivos = Color.objects.filter(tipo='VIVOS').order_by('-popularidad')
    return render(request, 'colormania/user/colores/vivos.html', {'colores_vivos': colores_vivos})

def pasteles(request):
    colores_pasteles = Color.objects.filter(tipo='PASTELES').order_by('-popularidad')
    return render(request, 'colormania/user/colores/pasteles.html', {'colores_pasteles': colores_pasteles})

def grises(request):
    colores_grises = Color.objects.filter(tipo='GRISES').order_by('-popularidad')
    return render(request, 'colormania/user/colores/grises.html', {'colores_grises': colores_grises})

# === CREAR USUARIO ===
def crear_usuario(request):
    if request.method == 'POST':
        Usuario.objects.create(
            nombre=request.POST['nombre'],
            apellido=request.POST['apellido'],
            email=request.POST['email'],
            telefono=request.POST.get('telefono', ''),
            contraseña=request.POST['contraseña'],
            pais=request.POST['pais'],
            estado=request.POST['estado'],
            ciudad=request.POST['ciudad'],
            codigo_postal=request.POST['codigo_postal'],
            calle=request.POST['calle'],
            num_domicilio=request.POST['num_domicilio'],
            detalles=request.POST.get('detalles', 'INFORMACION DEL DOMICILIO')
        )
        messages.success(request, "Usuario creado con éxito!")
        return redirect('lista_usuarios')
    
    paises_choices = Usuario._meta.get_field('pais').choices
    return render(request, 'colormania/admin/acciones/crear_usuario.html', {
        'paises_choices': paises_choices
    })

# === ACTUALIZAR USUARIO ===
def actualizar_usuario(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)
    
    if request.method == 'POST':
        usuario.nombre = request.POST['nombre']
        usuario.apellido = request.POST['apellido']
        usuario.email = request.POST['email']
        usuario.telefono = request.POST.get('telefono', '')
        if request.POST.get('contraseña'):
            usuario.contraseña = request.POST['contraseña']
        usuario.pais = request.POST['pais']
        usuario.estado = request.POST['estado']
        usuario.ciudad = request.POST['ciudad']
        usuario.codigo_postal = request.POST['codigo_postal']
        usuario.calle = request.POST['calle']
        usuario.num_domicilio = request.POST['num_domicilio']
        usuario.detalles = request.POST.get('detalles', usuario.detalles)
        usuario.save()
        messages.success(request, "Usuario actualizado!")
        return redirect('lista_usuarios')
    
    paises_choices = Usuario._meta.get_field('pais').choices
    return render(request, 'colormania/admin/acciones/actualizar_usuario.html', {
        'u': usuario,
        'paises_choices': paises_choices
    })

# === ELIMINAR USUARIO ===
def eliminar_usuario(request, pk):
    usuario = get_object_or_404(Usuario, pk=pk)
    if request.method == 'POST':
        usuario.delete()
        messages.success(request, "Usuario eliminado correctamente.")
        return redirect('lista_usuarios')
    
    return render(request, 'colormania/admin/acciones/eliminar_usuario.html', {
        'u': usuario
    })

def crear_color(request):
    if request.method == 'POST':
        Color.objects.create(
            codigo=request.POST['codigo'].replace('#', '').upper(),
            descripcion=request.POST['descripcion'],
            tipo=request.POST['tipo'],
            popularidad=request.POST.get('popularidad', 50)
        )
        messages.success(request, "¡Color creado con éxito!")
        return redirect('admin_colores')

    return render(request, 'colormania/admin/acciones/crear_color.html')

# === ACTUALIZAR COLOR ===
def actualizar_color(request, pk):
    color = get_object_or_404(Color, pk=pk)
    
    if request.method == 'POST':
        color.codigo = request.POST['codigo'].replace('#', '').upper()
        color.descripcion = request.POST['descripcion']
        color.tipo = request.POST['tipo']
        color.popularidad = request.POST.get('popularidad', color.popularidad)
        color.save()
        messages.success(request, "¡Color actualizado!")
        return redirect('admin_colores')

    return render(request, 'colormania/admin/acciones/actualizar_color.html', {'c': color})

# === ELIMINAR COLOR ===
def eliminar_color(request, pk):
    color = get_object_or_404(Color, pk=pk)
    
    if request.method == 'POST':
        color.delete()
        messages.success(request, "¡Color eliminado!")
        return redirect('admin_colores')

    return render(request, 'colormania/admin/acciones/eliminar_color.html', {'c': color})

def crear_sellador(request):
    if request.method == 'POST':
        sellador = Sellador.objects.create(
            nombre=request.POST['nombre'],
            descripcion=request.POST['descripcion'],
            precio=request.POST['precio'],
            stock=request.POST['stock'],
        )
        if 'foto_sellador' in request.FILES:
            sellador.foto_sellador = request.FILES['foto_sellador']
        sellador.save()
        messages.success(request, "¡Sellador creado con éxito!")
        return redirect('admin_selladores')
    
    return render(request, 'colormania/admin/acciones/crear_sellador.html')

# === ACTUALIZAR SELLADOR ===
def actualizar_sellador(request, pk):
    sellador = get_object_or_404(Sellador, pk=pk)
    
    if request.method == 'POST':
        sellador.nombre = request.POST['nombre']
        sellador.descripcion = request.POST['descripcion']
        sellador.precio = request.POST['precio']
        sellador.stock = request.POST['stock']
        if 'foto_sellador' in request.FILES:
            sellador.foto_sellador = request.FILES['foto_sellador']
        sellador.save()
        messages.success(request, "¡Sellador actualizado!")
        return redirect('admin_selladores')
    
    return render(request, 'colormania/admin/acciones/actualizar_sellador.html', {'s': sellador})

# === ELIMINAR SELLADOR ===
def eliminar_sellador(request, pk):
    sellador = get_object_or_404(Sellador, pk=pk)
    
    if request.method == 'POST':
        sellador.delete()
        messages.success(request, "¡Sellador eliminado!")
        return redirect('admin_selladores')
    
    return render(request, 'colormania/admin/acciones/eliminar_sellador.html', {'s': sellador})

def crear_producto(request):
    if request.method == 'POST':
        producto = Producto.objects.create(
            nombre=request.POST['nombre'],
            descripcion=request.POST['descripcion'],
            precio=request.POST['precio'],
            stock=request.POST['stock'],
        )
        if 'foto_producto' in request.FILES:
            producto.foto_producto = request.FILES['foto_producto']
        producto.save()
        messages.success(request, "¡Producto creado con éxito!")
        return redirect('admin_productos')
    
    return render(request, 'colormania/admin/acciones/crear_producto.html')

# === ACTUALIZAR PRODUCTO ===
def actualizar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    
    if request.method == 'POST':
        producto.nombre = request.POST['nombre']
        producto.descripcion = request.POST['descripcion']
        producto.precio = request.POST['precio']
        producto.stock = request.POST['stock']
        if 'foto_producto' in request.FILES:
            producto.foto_producto = request.FILES['foto_producto']
        producto.save()
        messages.success(request, "¡Producto actualizado!")
        return redirect('admin_productos')
    
    return render(request, 'colormania/admin/acciones/actualizar_producto.html', {'p': producto})

# === ELIMINAR PRODUCTO ===
def eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    
    if request.method == 'POST':
        producto.delete()
        messages.success(request, "¡Producto eliminado!")
        return redirect('admin_productos')
    
    return render(request, 'colormania/admin/acciones/eliminar_producto.html', {'p': producto})

def crear_pintura(request):
    if request.method == 'POST':
        pintura = Pintura.objects.create(
            nombre=request.POST['nombre'],
            descripcion=request.POST['descripcion'],
            precio=request.POST['precio'],
            stock=request.POST['stock'],
        )
        if 'foto_pintura' in request.FILES:
            pintura.foto_pintura = request.FILES['foto_pintura']
        pintura.save()
        messages.success(request, "¡Pintura creada con éxito!")
        return redirect('admin_pinturas')
    
    return render(request, 'colormania/admin/acciones/crear_pintura.html')

# === ACTUALIZAR PINTURA ===
def actualizar_pintura(request, pk):
    pintura = get_object_or_404(Pintura, pk=pk)
    
    if request.method == 'POST':
        pintura.nombre = request.POST['nombre']
        pintura.descripcion = request.POST['descripcion']
        pintura.precio = request.POST['precio']
        pintura.stock = request.POST['stock']
        if 'foto_pintura' in request.FILES:
            pintura.foto_pintura = request.FILES['foto_pintura']
        pintura.save()
        messages.success(request, "¡Pintura actualizada!")
        return redirect('admin_pinturas')
    
    return render(request, 'colormania/admin/acciones/actualizar_pintura.html', {'p': pintura})

# === ELIMINAR PINTURA ===
def eliminar_pintura(request, pk):
    pintura = get_object_or_404(Pintura, pk=pk)
    
    if request.method == 'POST':
        pintura.delete()
        messages.success(request, "¡Pintura eliminada!")
        return redirect('admin_pinturas')
    
    return render(request, 'colormania/admin/acciones/eliminar_pintura.html', {'p': pintura})

def subir_inspiracion(request):
    if request.method == 'POST':
        Inspiracion.objects.create(imagen=request.FILES['imagen'])
        messages.success(request, "¡Imagen subida!")
        return redirect('admin_inspiracion')
    return render(request, 'colormania/admin/acciones/subir_inspiracion.html')

def ver_inspiracion(request):
    imagenes = Inspiracion.objects.all()
    return render(request, 'colormania/user/ver_inspiracion.html', {
        'imagenes': imagenes
    })

# Panel de administrador (ver + eliminar)
def admin_inspiracion(request):
    imagenes = Inspiracion.objects.all()
    return render(request, 'colormania/admin/admin_inspiracion.html', {
        'imagenes': imagenes
    })


# Eliminar imagen
def eliminar_inspiracion(request, pk):
    img = get_object_or_404(Inspiracion, pk=pk)
    
    if request.method == 'POST':
        img.delete()
        messages.success(request, "Imagen eliminada correctamente")
        return redirect('admin_inspiracion')
    
    return render(request, 'colormania/admin/acciones/eliminar_inspiracion.html', {'img': img})


def personalizar_pintura(request, pintura_id):
    pintura = get_object_or_404(Pintura, id=pintura_id)

    if request.method == 'POST':
        color = request.POST.get('color', '').strip().upper()

        # Validar que sea un color válido
        if not color or len(color) != 7 or not color.startswith('#'):
            messages.error(request, "Por favor elige un color válido")
            return redirect('personalizar_pintura', pintura_id=pintura_id)

        try:
            # OBTENER EL USUARIO REAL (tu modelo Usuario, no request.user)
            usuario = Usuario.objects.get(id=request.session['usuario_id'])

            # 1. Crear el objeto Personalizado
            personalizado = Personalizado.objects.create(
                pintura=pintura,
                color=color
                # usuario=usuario  ← solo si tu modelo lo permite, si no, quítalo
            )

            # 2. Obtener o crear el ItemCarrito del usuario
            item_carrito, created = ItemCarrito.objects.get_or_create(
                usuario=usuario,
                defaults={
                    'cantidad_productos': 0,
                    'cantidad_selladores': 0,
                    'cantidad_personalizados': 0
                }
            )

            # 3. Agregar el personalizado al carrito
            item_carrito.personalizados.add(personalizado)
            item_carrito.cantidad_personalizados += 1
            item_carrito.save()

            messages.success(request, f"¡Tu {pintura.nombre} personalizada ({color}) se agregó al carrito!")
            return redirect('ver_carrito')

        except Usuario.DoesNotExist:
            messages.error(request, "Error de sesión. Inicia sesión de nuevo.")
            return redirect('login')

    return render(request, 'colormania/personalizar.html', {
        'pintura': pintura
    })


def ver_carrito(request):
    try:
        usuario = Usuario.objects.get(id=request.session['usuario_id'])
        item_carrito = ItemCarrito.objects.filter(usuario=usuario).first()
    except:
        item_carrito = None

    return render(request, 'colormania/carrito.html', {
        'item_carrito': item_carrito
    })

def agregar_sellador(request, sellador_id):
    sellador = get_object_or_404(Sellador, id=sellador_id)
    
    # Verificar que haya stock
    if sellador.stock <= 0:
        messages.error(request, f"¡Lo sentimos! {sellador.nombre} está agotado.")
        return redirect('ver_selladores')  # o la página donde muestras los selladores

    # Obtener el usuario real desde la sesión
    usuario = Usuario.objects.get(id=request.session['usuario_id'])
    
    # Obtener o crear el ItemCarrito
    item_carrito, created = ItemCarrito.objects.get_or_create(
        usuario=usuario,
        defaults={
            'cantidad_productos': 0,
            'cantidad_selladores': 0,
            'cantidad_personalizados': 0
        }
    )
    
    # Agregar el sellador y aumentar cantidad
    item_carrito.selladores.add(sellador)
    item_carrito.cantidad_selladores += 1
    item_carrito.save()

    messages.success(request, f"¡{sellador.nombre} agregado al carrito!")
    return redirect('ver_carrito')

def agregar_producto(request, producto_id):  # ← ¡AQUÍ ESTABA EL ERROR!
    producto = get_object_or_404(Producto, id=producto_id)
    
    # Obtener usuario real
    usuario = Usuario.objects.get(id=request.session['usuario_id'])
    
    # Obtener o crear ItemCarrito
    item_carrito, created = ItemCarrito.objects.get_or_create(
        usuario=usuario,
        defaults={
            'cantidad_productos': 0,
            'cantidad_selladores': 0,
            'cantidad_personalizados': 0
        }
    )
    
    # Agregar producto y aumentar cantidad
    item_carrito.productos.add(producto)
    item_carrito.cantidad_productos += 1
    item_carrito.save()
    
    messages.success(request, f"¡{producto.nombre} agregado al carrito!")
    return redirect('ver_carrito')