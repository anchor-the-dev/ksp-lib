"""
Upozornění oficiálně podporované způsoby autentikace
jsou pouze přes api token https://ksp.mff.cuni.cz/auth/apitoken.cgi,
nebo přes login with cookies a to je sice oficiálně podporované,
ale v api specifikaci to není doporučené.
To že poskytuju funkci get_cookie neznamená že je dobré ji používat.
"""
from pprint import pprint

import requests

BASE = "https://ksp.mff.cuni.cz/api"
class Api:
    """
    Třída pro komunikaci se ksp API. 
    Podporuje 100% API specifikace (teda alespoň myslým).
    """
    def __init__(self):
        self.token = None
        self.headers = {}

    def tasks_list(self, cviciste=False):
        """
        Seznam aktuálně řešitelných úloh (nevyžaduje autentikaci)
        parametr cviciste (bool) pokud je True vrátí i úlohy ze cviciste
        """
        if cviciste:
            params = {"set":"cviciste"}
        else:
            params = {"set":""}

        r = requests.get(f"{BASE}/tasks/list", timeout=10, params=params)
        if r.status_code == 200:
            return r.json()
        print(r.text)
        print(r.status_code)
        return None


    def tasks_status(self, task):
        """
        Získá stav úlohy

        task: id úlohy např. 39-Z2-1 (ročník 39 kategorie Začátečnická série 2 úloha 1)
       """
        r = requests.get(f"{BASE}/tasks/status",
                         timeout=10,
                         headers=self.headers,
                         params={"task":task})
        if r.status_code == 200:
            return r.json()
        print(r.text)
        print(r.status_code)
        return None


    def tasks_submit(self, task, subtask, data, typ="txt"):
        """
        Odevzdá řešení úlohy

        task: id úlohy např. 39-Z2-1 (ročník 39 kategorie Začátečnická série 2 úloha 1)
        subtask: kolikátý vstup to je 1-5
        data: řešení buď string nebo bytes pdfka 
        typ: default txt pokud je nastavené na cokoli jiné odevzdává se jako pdf
        """
        params = {
                  "task":task,
                  "subtask":subtask
                  }
        head = self.headers
        if typ == "txt":
            head ["Content-Type"] = "text/plain"

            r = requests.post(f"{BASE}/tasks/submit",
                              timeout=10,
                              params=params,
                              headers=head,
                              data=data
                              )

            if r.status_code == 200:
                return r.json()

            print(r.status_code)
            print(r.text)
            return r.json()

        head ["Content-Type"] = "application/pdf"
        r = requests.post(f"{BASE}/tasks/submit",
                          timeout=10,
                          params=params,
                          headers=head,
                          data=data
                          )
        if r.status_code == 200:
            return r.json()

        print(r.status_code)
        print(r.text)
        return r.json()

    def tasks_input(self, task, subtask, generate):
        """
        Stáhne vstup pro úlohu

        task:  id úlohy např. 39-Z2-1 (ročník 39 kategorie Začátečnická série 2 úloha 1)
        subtask: ID podúlohy
        generate: Při stahování vstupu rovnou vygenerovat nový s novou platností.
        """
        params = {
                  "task":task,
                  "subtask":subtask,
                  "generate":str(generate).lower()
                  }

        r = requests.post(f"{BASE}/tasks/input", timeout=10, params=params, headers=self.headers)

        if r.status_code == 200:
            return r.text

        print(r.status_code)
        print(r.text)
        return None


    def tasks_generate(self, task, subtask):
        """
        Vygeneruje vstup pro úlohu.
        task:  id úlohy např. 39-Z2-1 (ročník 39 kategorie Začátečnická série 2 úloha 1)
        subtask: ID podúlohy
        """
        params = {
                  "task":task,
                  "subtask":subtask
                  }

        r = requests.post(f"{BASE}/tasks/generate", timeout=10, params=params, headers=self.headers)

        if r.status_code == 200:
            return r.json()
        print(r.status_code)
        print(r.json())
        return r.json()

    def get_cookie(self, login, password):
        """
        Tahle funkce není doporučená pro použití není z oficiální api specifikace může se měnit.
        Vrací pouze hodnotu cookie "ksp_auth" nebo None pokud selhala autentikace.

        login: login nebo email
        password: heslo

        return: str, None
        """
        data = {"login":login,
                "passwd":password,
                "redirect":"https://ksp.mff.cuni.cz/",
                "submit":"Přihlásit"
                }
        r = requests.post("https://ksp.mff.cuni.cz/auth/login.cgi",
                          allow_redirects=False,
                          data=data,
                          timeout=10
                          )
        if r.status_code == 303:
            return r.cookies.get("ksp_auth")
        return None

    def auth(self, token=None, cookie=None):
        """
        Autentikace pomocí tokenu nebo pomocí cookies. 
        Podle API specifikace se nedoporučuje se používat autentikaci z cookie.
        Vrací True or False True pokud autentikace proběhla v pořádku False když ne.

        token: KSP api token
        cookie: cookie ze webové stránky ze kterého se vygeneruje tmp token

        return: bool
        """
        if token is not None:
            self.token = token
            self.headers = {"Authorization": f"Bearer {self.token}"}
            return True

        if cookie is not None:
            cookies = {"ksp_auth":cookie}
            r = requests.post(f"{BASE}/auth/x-get-token", timeout=10, cookies=cookies)
            if r.status_code == 200:
                self.token = r.json()["token"]
                self.headers = {"Authorization": f"Bearer {self.token}"}
                return True
            print(r.text)
            return False

        print("Nebyla poskytnuta žádná autentikační možnost")
        return False

if __name__=="__main__":
    import os
    a = Api()
    a.auth(os.getenv("KSP_TOKEN"))
    i = a.tasks_status("39-Z2-2")
    pprint(i)
