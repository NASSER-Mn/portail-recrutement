from django import template

register = template.Library()

STATUS_BADGE_CLASSES = {
    'RECUE': 'badge-status-recue',
    'ANALYSE': 'badge-status-analyse',
    'PRESELECTIONNEE': 'badge-status-preselectionnee',
    'ENTRETIEN_PLANIFIE': 'badge-status-entretien',
    'ENTRETIEN_REALISE': 'badge-status-entretien-realise',
    'RETENUE': 'badge-status-retenue',
    'REJETEE': 'badge-status-rejetee',
    'ARCHIVEE': 'badge-status-archivee',
}

STATUS_PROGRESS = {
    'RECUE': 12,
    'ANALYSE': 28,
    'PRESELECTIONNEE': 45,
    'ENTRETIEN_PLANIFIE': 62,
    'ENTRETIEN_REALISE': 78,
    'RETENUE': 100,
    'REJETEE': 100,
    'ARCHIVEE': 100,
}

@register.filter
def status_badge_class(value):
    return STATUS_BADGE_CLASSES.get(value, 'badge-status-default')

@register.filter
def status_progress(value):
    return STATUS_PROGRESS.get(value, 10)
