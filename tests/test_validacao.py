import unittest
import pandas as pd

from app import validar_dataframe


class TesteValidacao(unittest.TestCase):
    def test_identifica_campo_vazio(self):
        dados = pd.DataFrame([{"nome": "Ana", "email": ""}])
        problemas = validar_dataframe(dados)
        self.assertTrue(any(item["tipo"] == "Campo vazio" for item in problemas))

    def test_identifica_registro_duplicado(self):
        dados = pd.DataFrame([
            {"nome": "Ana", "email": "ana@example.com"},
            {"nome": "Ana", "email": "ana@example.com"},
        ])
        problemas = validar_dataframe(dados)
        self.assertEqual(sum(item["tipo"] == "Registro duplicado" for item in problemas), 2)


if __name__ == "__main__":
    unittest.main()
