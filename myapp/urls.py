from django.urls import path

from . import views


urlpatterns = [
    path("", views.welcome_view, name="welcome"),
    path("about/", views.about_view, name="about"),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("home/", views.home_view, name="home"),
    path("cart/add/<slug:product_slug>/", views.cart_add_view, name="cart_add"),
    path(
        "cart/remove/<slug:product_slug>/",
        views.cart_remove_view,
        name="cart_remove",
    ),
    path("contact/", views.contact_view, name="contact"),
    path("logout/", views.logout_view, name="logout"),
]
