from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import ContactInquiryForm, LoginForm, RegisterForm

SESSION_TIMEOUT_SECONDS = 2 * 60

PRODUCTS = (
    {
        "slug": "rasam",
        "name": "Rasam Spice Blend",
        "category": "SOUP & COMFORT",
        "pack_lines": ("RASAM", "BLEND"),
        "style": "product-card-rasam",
        "description": "A peppery, warming blend for a bright bowl of tomato rasam.",
    },
    {
        "slug": "sambar",
        "name": "Sambar Spice Blend",
        "category": "A TABLE CLASSIC",
        "pack_lines": ("SAMBAR", "BLEND"),
        "style": "product-card-sambar",
        "description": "A familiar, aromatic blend for vegetables, lentils, and sambar.",
        "image": "myapp/imgi_26_story2nd.webp",
        "image_alt": "Speedine Sadhya Sambar package with a prepared sambar dish",
    },
    {
        "slug": "chicken-curry",
        "name": "Chicken Curry Mix",
        "category": "WARM & FRAGRANT",
        "pack_lines": ("CHICKEN", "CURRY"),
        "style": "product-card-chicken",
        "description": "A fragrant mix for a rich, slow-simmered chicken curry.",
    },
    {
        "slug": "fish-curry",
        "name": "Fish Curry Mix",
        "category": "COASTAL FAVORITE",
        "pack_lines": ("FISH", "CURRY"),
        "style": "product-card-fish",
        "description": "A coastal-inspired blend for fish curry with coconut.",
    },
)
PRODUCTS_BY_SLUG = {product["slug"]: product for product in PRODUCTS}


def _get_cart(request):
    stored_cart = request.session.get("shopping_cart", {})
    invalid_cart = not isinstance(stored_cart, dict)
    if invalid_cart:
        stored_cart = {}

    cart = {}
    for product_slug, quantity in stored_cart.items():
        if (
            product_slug in PRODUCTS_BY_SLUG
            and type(quantity) is int
            and quantity > 0
        ):
            cart[product_slug] = quantity
        else:
            invalid_cart = True

    if invalid_cart:
        request.session["shopping_cart"] = cart
        messages.error(request, "Some invalid entries were cleared from your cart.")

    return cart


def welcome_view(request):
    return render(request, "myapp/splash.html")


def about_view(request):
    return render(
        request,
        "myapp/welcome.html",
        {"contact_form": ContactInquiryForm()},
    )


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"].strip().lower()
        user = authenticate(
            request,
            email=email,
            password=form.cleaned_data["password"],
        )
        if user is not None:
            login(request, user)
            request.session.set_expiry(SESSION_TIMEOUT_SECONDS)
            return redirect("home")
        form.add_error(None, "The email or password you entered is incorrect.")

    return render(request, "myapp/login.html", {"form": form})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Your account has been created. Please sign in.")
        return redirect("login")

    return render(request, "myapp/register.html", {"form": form})


@require_POST
def contact_view(request):
    form = ContactInquiryForm(request.POST)
    if form.is_valid():
        form.save()
        messages.success(request, "Thank you. Your inquiry has been sent to our team.")
        return redirect(f"{reverse('about')}#contact")

    return render(
        request,
        "myapp/welcome.html",
        {"contact_form": form},
        status=400,
    )


@login_required
def home_view(request):
    cart = _get_cart(request)
    cart_items = [
        {
            "slug": product["slug"],
            "name": product["name"],
            "quantity": cart[product["slug"]],
        }
        for product in PRODUCTS
        if product["slug"] in cart
    ]
    return render(
        request,
        "myapp/index.html",
        {
            "products": PRODUCTS,
            "cart_items": cart_items,
            "cart_count": sum(cart.values()),
        },
    )


@login_required
@require_POST
def cart_add_view(request, product_slug):
    product = PRODUCTS_BY_SLUG.get(product_slug)
    if product is None:
        messages.error(request, "That product is not available.")
        return redirect("home")

    cart = _get_cart(request)
    cart[product_slug] = cart.get(product_slug, 0) + 1
    request.session["shopping_cart"] = cart
    messages.success(request, f'{product["name"]} added to your cart.')
    return redirect(f"{reverse('home')}#products")


@login_required
@require_POST
def cart_remove_view(request, product_slug):
    cart = _get_cart(request)
    if product_slug not in cart:
        messages.error(request, "That item is not in your cart.")
        return redirect(f"{reverse('home')}#cart")

    del cart[product_slug]
    request.session["shopping_cart"] = cart
    messages.success(request, "Item removed from your cart.")
    return redirect(f"{reverse('home')}#cart")


@require_POST
@login_required
def logout_view(request):
    logout(request)
    return redirect("welcome")
