from django.core.management.base import BaseCommand
from accounts.models import Competence


class Command(BaseCommand):
    help = 'Ajoute toutes les matières de L1 dans la base de données'

    def handle(self, *args, **kwargs):
        # Liste complète des matières L1
        matieres = [
            # SEMESTRE 1
            "MTH1121 : Logique, arithmétique et ses applications",
            "MTH1122 : Algèbre linéaire et applications",
            "MTH1122 : Analyse et applications",
            "MTH1123 : Analyse combinatoire et calcul des probabilités",
            "MTH1123 : Statistiques inférentielles et applications",
            "INF1124 : Architecture et topologie des réseaux informatiques",
            "INF1125 : Utilisation et administration sous Windows/Linux",
            "INF1125 : Outils de base en informatique",
            "INF1126 : Algorithmique",
            "INF1126 : Langage C",
            "DRP1127 : Déontologie et droit liés aux TIC",
            "TCC1128 : Techniques d'expression écrite et orale",
            
            # SEMESTRE 2
            "INF1221 : Administration des réseaux sous Windows/Linux",
            "MTH1222 : Suites et séries numériques",
            "MTH1222 : Équations différentielles et calcul intégral",
            "INF1223 : Projet intégrateur",
            "INF1224 : Théorie des graphes et applications",
            "INF1224 : Recherche opérationnelle et applications",
            "INF1225 : Développement web",
            "INF1225 : Infographie",
            "INF1226 : Théorie des bases de données et algèbre relationnelle",
            "INF1226 : SGBD et langage SQL",
            "INF1227 : Programmation python",
            "ANG1228 : Anglais technique",
        ]

        self.stdout.write("Ajout des matieres dans la base de donnees...")
        count_added = 0
        count_existing = 0

        for matiere in matieres:
            competence, created = Competence.objects.get_or_create(nom=matiere)
            if created:
                count_added += 1
                self.stdout.write(self.style.SUCCESS(f"[OK] Ajoute: {matiere}"))
            else:
                count_existing += 1
                self.stdout.write(f"[INFO] Existe deja: {matiere}")

        self.stdout.write("\nResume:")
        self.stdout.write(self.style.SUCCESS(f"   [OK] {count_added} matieres ajoutees"))
        self.stdout.write(f"   [INFO] {count_existing} matieres existaient deja")
        self.stdout.write(f"   [TOTAL] {len(matieres)} matieres")
        self.stdout.write(self.style.SUCCESS("\nTermine!"))

# Made with Bob
