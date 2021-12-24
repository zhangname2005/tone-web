# django-rest-framework
# doc: https://www.django-rest-framework.org/

REST_FRAMEWORK = {
    'DEFAULT_PAGINATION_CLASS': 'tone.core.common.pagination.StandardResultPagination',
    'EXCEPTION_HANDLER': 'tone.core.common.exceptions.exception_handler.common_exception_handler',

    # 'DEFAULT_SCHEMA_CLASS': 'rest_framework.schemas.coreapi.AutoSchema',
    # 'DEFAULT_AUTHENTICATION_CLASSES': ['rest_framework.authentication.TokenAuthentication'],
    # 'DEFAULT_FILTER_BACKENDS': ['django_filters.rest_framework.DjangoFilterBackend'],
    # 'DEFAULT_PERMISSION_CLASSES': ('rest_framework.permissions.AllowAny',),
    # 'DEFAULT_AUTHENTICATION_CLASSES': [],
}

# django-cors-headers setting
CORS_ORIGIN_ALLOW_ALL = True
