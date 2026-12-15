from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from recipes.models.recipe_models import Recipe, RecipeIngredient


class RecipeSearchTests(TestCase):
    """HTMX search must stay on the recipe side of is_sub_recipe.

    These requests send HX-Request so they hit search() instead of
    get_queryset(). The list queryset path also reads the cache.
    """

    @classmethod
    def setUpTestData(cls):
        author = get_user_model().objects.create_user(username='searcher', password='pass1234')
        cls.recipe = Recipe.objects.create(
            title='Shared Soup',
            author=author,
            is_sub_recipe=False,
        )
        cls.sub_recipe = Recipe.objects.create(
            title='Shared Soup',
            author=author,
            is_sub_recipe=True,
        )
        cls.ingredient_recipe = Recipe.objects.create(
            title='Weeknight Pasta',
            author=author,
            is_sub_recipe=False,
        )
        cls.ingredient_sub_recipe = Recipe.objects.create(
            title='Pesto Base',
            author=author,
            is_sub_recipe=True,
        )
        RecipeIngredient.objects.create(recipe=cls.ingredient_recipe, name='basil')
        RecipeIngredient.objects.create(recipe=cls.ingredient_sub_recipe, name='basil')
        RecipeIngredient.objects.create(recipe=cls.sub_recipe, name='basil')

    def recipe_search(self, **params):
        return self.client.get(
            reverse('recipes:recipe_search'),
            params,
            HTTP_HX_REQUEST='true',
        )

    def sub_recipe_search(self, **params):
        return self.client.get(
            reverse('recipes:sub_recipe_search'),
            params,
            HTTP_HX_REQUEST='true',
        )

    def test_title_search_excludes_sub_recipes(self):
        response = self.recipe_search(search_text='Shared Soup', searchType='title')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.detail_href(self.recipe))
        self.assertNotContains(response, self.detail_href(self.sub_recipe))

    def test_ingredient_search_excludes_sub_recipes(self):
        response = self.recipe_search(search_text='basil', searchType='ingredient')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.detail_href(self.ingredient_recipe))
        self.assertNotContains(response, self.detail_href(self.sub_recipe))
        self.assertNotContains(response, self.detail_href(self.ingredient_sub_recipe))

    def test_missing_search_type_defaults_to_title(self):
        response = self.recipe_search(search_text='Shared Soup')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.detail_href(self.recipe))
        self.assertNotContains(response, self.detail_href(self.ingredient_recipe))

    def test_blank_search_type_defaults_to_title(self):
        response = self.recipe_search(search_text='Weeknight', searchType='   ')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.detail_href(self.ingredient_recipe))
        self.assertNotContains(response, self.detail_href(self.recipe))

    def test_unknown_search_type_is_rejected(self):
        response = self.recipe_search(search_text='Shared Soup', searchType='other')

        self.assertEqual(response.status_code, 400)
        self.assertJSONEqual(response.content, {'error': 'Invalid search type'})

    def test_sub_recipe_title_search_excludes_regular_recipes(self):
        response = self.sub_recipe_search(search_text='Shared Soup', searchType='title')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.sub_detail_href(self.sub_recipe))
        self.assertNotContains(response, self.sub_detail_href(self.recipe))

    def test_sub_recipe_missing_search_type_defaults_to_title(self):
        response = self.sub_recipe_search(search_text='Pesto')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.sub_detail_href(self.ingredient_sub_recipe))
        self.assertNotContains(response, self.sub_detail_href(self.sub_recipe))

    def test_sub_recipe_unknown_search_type_still_searches_ingredients(self):
        response = self.sub_recipe_search(search_text='basil', searchType='other')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.sub_detail_href(self.ingredient_sub_recipe))
        self.assertContains(response, self.sub_detail_href(self.sub_recipe))
        self.assertNotContains(response, self.sub_detail_href(self.ingredient_recipe))

    def detail_href(self, recipe):
        return f'href="{reverse("recipes:detail", args=[recipe.pk])}"'

    def sub_detail_href(self, recipe):
        return f'href="{reverse("recipes:sub_recipes_detail", args=[recipe.pk])}"'
