# DomoLink Free Mobile

Intégration Home Assistant (HACS) pour **Free Mobile** (Espace Abonné `mobile.free.fr`), issue de l'analyse de l'application officielle `fr.free.moncomptefree`.

## Fonctionnalités
- Authentification sécurisée avec support **2FA OTP** (SMS ou bascule Email) et sauvegarde `trustUuid`.
- Rafraîchissement automatique du Bearer Token (`refreshToken`) et flux de ré-authentification natif (`reauth`).
- Support **multi-lignes** automatique depuis `/account/api/subscriber/{login}` (appareils nommés avec les 2 derniers chiffres uniquement pour préserver la confidentialité du numéro).
- **Capteurs** : Data nationale & roaming (Go), appels nationaux (min), SMS/MMS, hors-forfait (€), date de remise à zéro, forfait, dernière facture et impayés.
- **Capteurs binaires** : 5G, Avantage Freebox, alerte impayé, SIM active.
- **Interrupteurs** : activation/désactivation des options (`5G`, `5G SA`, `International`, `Voyage`, `Blocage numéros surtaxés`, `Data`, `Forfait bloqué`, `Notifications SMS`, `mVPN`).
- **Action administrateur (`domolink_free_mobile.get_puk`)** : récupération ponctuelle du code PUK à la demande, retourné uniquement dans la réponse de l'action (jamais stocké dans un capteur, le recorder ou une notification persistante).

---

## Installation

### Via HACS (recommandé)
1. Ouvrez **HACS** dans Home Assistant → **Intégrations**.
2. Recherchez **DomoLink Free Mobile** *(ou ajoutez le dépôt personnalisé `https://github.com/SocrateMobile/DomoLink-Free-Mobile` en catégorie **Intégration** via le menu `⋮` → **Dépôts personnalisés**)*.
3. Cliquez sur **Télécharger**, puis **redémarrez Home Assistant**.

---

## Configuration

1. Allez dans **Paramètres → Appareils et services → Ajouter une intégration** (`+`).
2. Recherchez et sélectionnez **DomoLink Free Mobile**.
3. **Étape 1 — Identifiants** :
   - **Identifiant Free Mobile** : votre identifiant abonné à 8 chiffres (celui utilisé sur `mobile.free.fr`).
   - **Mot de passe** : le mot de passe de votre Espace Abonné Free Mobile.
4. **Étape 2 — Validation 2FA (OTP)** :
   - Si Free Mobile demande une double authentification, un code à usage unique est envoyé par **SMS**.
   - Saisissez le code reçu dans le champ **Code de validation (OTP)** puis validez.
   - Si vous préférez recevoir le code par e-mail, cochez **Basculer sur l'envoi du code par e-mail** et soumettez le formulaire pour déclencher l'envoi par e-mail, puis saisissez le code reçu.
   - Une fois validé, l'appareil de confiance (`trustUuid`) est enregistré afin d'éviter de redemander le code 2FA à chaque rafraîchissement.

---

## Récupérer le code PUK (administrateurs uniquement)

Pour des raisons de sécurité, le code PUK n'est exposé ni dans un capteur ni dans une notification. Pour le consulter ponctuellement :

1. Ouvrez **Outils de développement → Actions** (compte administrateur requis).
2. Sélectionnez l'action **`domolink_free_mobile.get_puk`**.
3. *(Si vous avez plusieurs lignes)* Sélectionnez l'appareil cible (`device_id`) ou indiquez l'identifiant abonné (`login`).
4. Cliquez sur **Exécuter l'action** : le code PUK est renvoyé directement dans la réponse JSON de l'action. *(Note : Free Mobile envoie automatiquement un e-mail de sécurité à chaque consultation du code PUK.)*
