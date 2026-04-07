import factory
from factory.django import DjangoModelFactory
from apps.accounts.models import User


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User

    username = factory.Sequence(lambda n: f'user{n}')
    email = factory.LazyAttribute(lambda o: f'{o.username}@lexoffice.com')
    first_name = factory.Faker('first_name', locale='ar')
    last_name = factory.Faker('last_name', locale='ar')
    role = 'lawyer'
    is_active = True

    @factory.post_generation
    def password(self, create, extracted, **kwargs):
        password = extracted or 'testpass123'
        self.set_password(password)
        if create:
            self.save()


class ClientFactory(DjangoModelFactory):
    class Meta:
        model = 'clients.Client'

    first_name = factory.Faker('first_name', locale='ar')
    last_name = factory.Faker('last_name', locale='ar')
    client_type = 'individual'
    phone = factory.Sequence(lambda n: f'+9651{n:07d}')
    email = factory.LazyAttribute(lambda o: f'{o.first_name}.{o.last_name}@example.com')
    status = 'active'
    created_by = factory.SubFactory(UserFactory)


class CaseFactory(DjangoModelFactory):
    class Meta:
        model = 'cases.Case'

    title = factory.Faker('sentence', nb_words=5, locale='ar')
    case_type = 'civil'
    status = 'active'
    priority = 'medium'
    client = factory.SubFactory(ClientFactory)
    lead_lawyer = factory.SubFactory(UserFactory)
    created_by = factory.LazyAttribute(lambda o: o.lead_lawyer)
