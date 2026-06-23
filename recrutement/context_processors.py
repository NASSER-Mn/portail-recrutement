def notifications_context(request):
    """
    Ce fichier permet d'envoyer les informations des notifications
    vers toutes les pages HTML, surtout vers base.html.

    notifications_non_lues_count :
        nombre de notifications non lues.

    dernieres_notifications :
        les 3 dernières notifications affichées dans la navbar.
    """

    if request.user.is_authenticated:
        return {
            'notifications_non_lues_count': request.user.notifications.filter(lu=False).count(),
            'dernieres_notifications': request.user.notifications.all()[:3],
        }

    return {
        'notifications_non_lues_count': 0,
        'dernieres_notifications': [],
    }