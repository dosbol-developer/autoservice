SERVICE_TYPE_CHOICES = [
    ("DIAGNOSTICS", "Диагностика"),
    ("ENGINE", "Қозғалтқыш жөндеу"),
    ("CHASSIS", "Жүріс бөлігі (Ходовая)"),
    ("BODYWORK", "Шанақ жұмыстары"),
    ("OIL_CHANGE", "Май және сүзгі ауыстыру"),
]

SERVICE_TYPE_LABELS = dict(SERVICE_TYPE_CHOICES)

STATUS_CHOICES = [
    ("ACCEPTED", "Қабылданды"),
    ("IN_PROGRESS", "Жөнделуде"),
    ("COMPLETED", "Аяқталды"),
    ("CANCELLED", "Бас тартылды"),
]

STATUS_LABELS = dict(STATUS_CHOICES)