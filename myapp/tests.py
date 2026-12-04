from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import ContactInquiry


class AuthenticationPageTests(TestCase):
    def test_registration_creates_user_and_redirects_to_login(self):
        response = self.client.post(
            reverse("register"),
            {
                "name": "Taylor Green",
                "email": "taylor@example.com",
                "password": "a-very-strong-password-473!",
            },
        )

        self.assertRedirects(response, reverse("login"))
        user = get_user_model().objects.get(email="taylor@example.com")
        self.assertEqual(user.name, "Taylor Green")
        self.assertTrue(user.check_password("a-very-strong-password-473!"))

    def test_login_accepts_registered_email_and_password(self):
        user = get_user_model().objects.create_user(
            email="taylor@example.com",
            name="Taylor Green",
            password="a-very-strong-password-473!",
        )

        response = self.client.post(
            reverse("login"),
            {"email": "TAYLOR@example.com", "password": "a-very-strong-password-473!"},
        )

        self.assertRedirects(response, reverse("home"))
        self.assertIn("_auth_user_id", self.client.session)
        self.assertEqual(self.client.session.get_expiry_age(), 2 * 60)

    def test_login_rejects_incorrect_password(self):
        get_user_model().objects.create_user(
            email="taylor@example.com",
            name="Taylor Green",
            password="a-very-strong-password-473!",
        )

        response = self.client.post(
            reverse("login"),
            {"email": "taylor@example.com", "password": "incorrect-password"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "email or password you entered is incorrect")

    def test_home_shows_product_list_for_authenticated_users(self):
        user = get_user_model().objects.create_user(
            email="taylor@example.com",
            name="Taylor Green",
            password="a-very-strong-password-473!",
        )
        self.client.force_login(user)

        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "myapp/index.html")
        self.assertContains(response, "Speedline")
        self.assertContains(response, "Rasam Spice Blend")
        self.assertContains(response, "Choose your blends")
        self.assertContains(response, "Add to cart")
        self.assertContains(response, "Your cart")
        self.assertContains(response, "imgi_26_story2nd.webp")
        self.assertContains(response, "imgi_27_story2.webp")
        self.assertContains(response, "download.svg")
        self.assertContains(response, "Sign out")
        self.assertNotContains(response, "Register")
        self.assertNotContains(response, "Login")
        self.assertNotContains(response, "Sign in")

    def test_welcome_page_offers_login(self):
        response = self.client.get(reverse("welcome"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "myapp/splash.html")
        self.assertContains(response, "Sign in to browse")
        self.assertContains(response, "speedline-logo.png")
        self.assertContains(response, reverse("login"))

    def test_login_page_links_to_registration(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Create an account")
        self.assertContains(response, reverse("register"))

    def test_home_requires_login(self):
        response = self.client.get(reverse("home"))

        self.assertRedirects(response, reverse("login") + "?next=/home/")

    def test_splash_page_is_public_and_links_to_login(self):
        response = self.client.get(reverse("welcome"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Make every meal")
        self.assertContains(response, reverse("login"))
        self.assertNotContains(response, "Rasam Spice Blend")

    def test_about_page_keeps_brand_and_contact_content(self):
        response = self.client.get(reverse("about"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Speedline")
        self.assertContains(response, "Rasam Spice Blend")
        self.assertContains(response, "Let’s make")

    def test_contact_inquiry_is_saved(self):
        response = self.client.post(
            reverse("contact"),
            {
                "name": "Morgan Lee",
                "email": "morgan@example.com",
                "company": "Example Trading",
                "message": "Please share more about the fish curry blend.",
            },
        )

        self.assertRedirects(response, reverse("about") + "#contact")
        inquiry = ContactInquiry.objects.get(email="morgan@example.com")
        self.assertEqual(inquiry.name, "Morgan Lee")
        self.assertEqual(inquiry.company, "Example Trading")

    def test_adding_products_updates_cart_quantities_and_count(self):
        user = get_user_model().objects.create_user(
            email="taylor@example.com",
            name="Taylor Green",
            password="a-very-strong-password-473!",
        )
        self.client.force_login(user)

        for product_slug in ("rasam", "rasam", "sambar"):
            response = self.client.post(
                reverse("cart_add", kwargs={"product_slug": product_slug}),
            )
            self.assertEqual(response.status_code, 302)

        response = self.client.get(reverse("home"))

        self.assertContains(response, "3 items")
        self.assertContains(response, "Quantity: 2")
        self.assertContains(response, "Quantity: 1")

    def test_removing_item_clears_it_from_cart(self):
        user = get_user_model().objects.create_user(
            email="taylor@example.com",
            name="Taylor Green",
            password="a-very-strong-password-473!",
        )
        self.client.force_login(user)
        self.client.post(
            reverse("cart_add", kwargs={"product_slug": "rasam"}),
        )

        response = self.client.post(
            reverse("cart_remove", kwargs={"product_slug": "rasam"}),
        )

        self.assertRedirects(response, reverse("home") + "#cart")
        response = self.client.get(reverse("home"))
        self.assertContains(response, "0 items")
        self.assertContains(response, "Your cart is empty")

    def test_staff_can_view_registered_users_in_admin(self):
        user_model = get_user_model()
        staff_user = user_model.objects.create_superuser(
            email="admin@example.com",
            name="Admin User",
            password="a-very-strong-password-473!",
        )
        user_model.objects.create_user(
            email="taylor@example.com",
            name="Taylor Green",
            password="a-very-strong-password-473!",
        )
        self.client.force_login(staff_user)

        response = self.client.get(reverse("admin:myapp_user_changelist"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "taylor@example.com")

    def test_staff_can_add_user_in_admin(self):
        user_model = get_user_model()
        staff_user = user_model.objects.create_superuser(
            email="admin@example.com",
            name="Admin User",
            password="a-very-strong-password-473!",
        )
        self.client.force_login(staff_user)

        response = self.client.post(
            reverse("admin:myapp_user_add"),
            {
                "email": "newuser@example.com",
                "name": "New User",
                "password1": "a-different-strong-password-938!",
                "password2": "a-different-strong-password-938!",
                "is_active": "on",
                "_save": "Save",
            },
        )

        self.assertEqual(response.status_code, 302)
        user = user_model.objects.get(email="newuser@example.com")
        self.assertTrue(user.check_password("a-different-strong-password-938!"))

