import json
import unittest
import urllib.parse

from caca_sn import catalogos, ficha

IT = {
    "oid": "ZTF26x",
    "ra": 157.527366,
    "dec": 8.09058,
    "mjd0": 61338.5354,
    "mag": 18.87,
    "fonte": "ztf",
    "curva": [(0.0, 2, 18.87), (0.001, 2, 18.88)],
}
CFG = {"bot_id": 1, "bot_name": "b", "api_key": "k"}


def servicos(**troca):
    s = {
        "tns": lambda cfg, ra, dec: [],
        "gaia": lambda ra, dec: [],
        "skybot": lambda ra, dec, mjd: [],
        "ned": lambda ra, dec: {"nome": "WISEA J103006.48+080525.1", "z": 0.0528, "sep": 1.3},
        "nao_deteccao": lambda oid, mjd0: {"mjd": 61321.531, "fid": 2, "limite": 19.18},
        "nao_deteccao_rubin": lambda oid, mjd0: None,
        "estrela_movel": lambda ra, dec, mjd, mag: None,
    }
    s.update(troca)
    return s


class TesteVeredito(unittest.TestCase):
    def test_estrela_que_andou_bloqueia(self):
        motivo = "estrela de movimento próprio alto: Gaia DR3 3186021141200137472"
        f = ficha.montar(IT, CFG, servicos(estrela_movel=lambda ra, dec, mjd, mag: motivo))
        self.assertFalse(f["pronto"])
        self.assertIn(motivo, f["motivos"])

    def test_vizier_fora_nao_bloqueia(self):
        f = ficha.montar(IT, CFG, servicos(estrela_movel=lambda ra, dec, mjd, mag: catalogos.SEM_RESPOSTA))
        self.assertTrue(f["pronto"])
        self.assertIn("estrela_movel", f["falhas"])

    def test_pronto_e_magnitude_absoluta(self):
        f = ficha.montar(IT, CFG, servicos())
        self.assertTrue(f["pronto"], f["motivos"])
        self.assertEqual(f["M"], -18.0)  # AT 2026ahcq; à mão, só com cz/H0, dava -17.9
        self.assertIn("PRONTO", ficha.texto(f))

    def test_ja_no_tns(self):
        f = ficha.montar(IT, CFG, servicos(tns=lambda cfg, ra, dec: ["2026ahcq"]))
        self.assertFalse(f["pronto"])
        self.assertIn("2026ahcq", f["motivos"][0])

    def test_estrela_com_paralaxe(self):
        estrela = [{"source_id": 1, "g": 18.9, "paralaxe": 2.0, "paralaxe_sigma": 12.0, "sep": 0.3}]
        f = ficha.montar(IT, CFG, servicos(gaia=lambda ra, dec: estrela))
        self.assertTrue(any("estrela do Gaia" in m for m in f["motivos"]))

    def test_nucleo_de_galaxia_sem_paralaxe_nao_e_estrela(self):
        nucleo = [{"source_id": 1, "g": 21.0, "paralaxe": None, "paralaxe_sigma": None, "sep": 0.9}]
        self.assertTrue(ficha.montar(IT, CFG, servicos(gaia=lambda ra, dec: nucleo))["pronto"])

    def test_asteroide_e_sem_nao_deteccao(self):
        f = ficha.montar(IT, CFG, servicos(skybot=lambda ra, dec, mjd: ["(1234) Ceres"], nao_deteccao=lambda o, m: None))
        self.assertEqual(len(f["motivos"]), 2)

    def test_servico_fora_do_ar_nao_libera(self):
        def cai(ra, dec):
            raise OSError("timeout")

        f = ficha.montar(IT, CFG, servicos(gaia=cai))
        self.assertFalse(f["pronto"])
        self.assertIn("gaia", f["falhas"])
        self.assertTrue(any("gaia não respondeu" in m for m in f["motivos"]))

    def test_sem_credenciais_nao_libera(self):
        self.assertFalse(ficha.montar(IT, None, servicos())["pronto"])

    def test_uma_deteccao_so_espera(self):
        f = ficha.montar(dict(IT, curva=[(0.0, 2, 19.3)]), CFG, servicos())
        self.assertFalse(f["pronto"])
        self.assertIn("só 1 detecção", f["motivos"][0])

    def test_nuclear_avisa_mas_nao_bloqueia(self):
        f = ficha.montar(IT, CFG, servicos(ned=lambda ra, dec: {"nome": "G", "z": 0.094, "sep": 0.4}))
        self.assertTrue(f["pronto"])
        self.assertIn("núcleo", f["avisos"][0])
        self.assertIn("atenção: no núcleo", ficha.texto(f))


RUBIN = dict(IT, oid="LSST 171", fonte="rubin", motivos=["confiabilidade 1.00", "fonte nova"])


class TesteRubin(unittest.TestCase):
    def test_fonte_nova_sem_noite_anterior_libera(self):
        f = ficha.montar(RUBIN, CFG, servicos())
        self.assertTrue(f["pronto"], f["motivos"])

    def test_fonte_antiga_sem_nao_deteccao_bloqueia(self):
        velha = dict(RUBIN, motivos=["fonte já existia na referência (20% do brilho é novo)"])
        self.assertIn("sem última não-detecção (o TNS exige)", ficha.montar(velha, CFG, servicos())["motivos"])

    def test_nao_deteccao_pela_fotometria_forcada(self):
        fp = [
            {"r:midpointMjdTai": 61300.1, "r:psfFlux": 50.0, "r:psfFluxErr": 100.0, "r:band": "g"},  # noite velha
            {"r:midpointMjdTai": 61320.1, "r:psfFlux": 80.0, "r:psfFluxErr": 60.0, "r:band": "r"},  # S/R 1.3: não-detecção
            {"r:midpointMjdTai": 61320.2, "r:psfFlux": 40.0, "r:psfFluxErr": 90.0, "r:band": "i"},  # mesma noite, mais rasa
            {"r:midpointMjdTai": 61320.3, "r:psfFlux": 900.0, "r:psfFluxErr": 50.0, "r:band": "r"},  # S/R 18: detecção
            {"r:midpointMjdTai": 61338.4, "r:psfFlux": 10.0, "r:psfFluxErr": 30.0, "r:band": "r"},  # mesma noite da descoberta
        ]
        nd = ficha.nao_deteccao_rubin("LSST 171", 61338.5, lambda url: fp)
        self.assertEqual((nd["mjd"], nd["fid"]), (61320.1, 2))
        self.assertEqual(nd["limite"], 25.21)  # 31.4 - 2.5 log10(5 x 60 nJy)

    def test_sem_noite_anterior_e_none(self):
        fp = [{"r:midpointMjdTai": 61343.03, "r:psfFlux": 3000.0, "r:psfFluxErr": 96.0, "r:band": "r"}]
        self.assertIsNone(ficha.nao_deteccao_rubin("LSST 171", 61343.06, lambda url: fp))

    def test_texto_diz_quando_o_servico_falhou(self):
        def cai(ra, dec):
            raise OSError("timeout")

        t = ficha.texto(ficha.montar(IT, CFG, servicos(gaia=cai, ned=cai)))
        self.assertIn("Gaia: não respondeu", t)
        self.assertIn("NED: não respondeu", t)


class TesteServicos(unittest.TestCase):
    def test_nao_deteccao_pega_a_ultima_antes(self):
        nd = [
            {"mjd": 61314.53, "fid": 2, "diffmaglim": 18.46},
            {"mjd": 61321.531, "fid": 2, "diffmaglim": 19.183},
            {"mjd": 61321.541, "fid": 2, "diffmaglim": 17.83},  # mais tarde na mesma noite, mas rasa
            {"mjd": 61339.0, "fid": 1, "diffmaglim": 20.0},
        ]
        self.assertEqual(ficha.nao_deteccao("x", 61338.5, lambda url: nd), {"mjd": 61321.531, "fid": 2, "limite": 19.18})
        self.assertIsNone(ficha.nao_deteccao("x", 61300.0, lambda url: nd))

    def test_gaia_le_tap(self):
        corpo = json.dumps({"data": [[42, 18.5, 2.0, 0.25, 0.256], [43, 21.0, None, None, 2.1]]}).encode()
        g = ficha.gaia(1.0, 2.0, lambda url: corpo)
        self.assertEqual(g[0], {"source_id": 42, "g": 18.5, "paralaxe": 2.0, "paralaxe_sigma": 8.0, "sep": 0.26})
        self.assertIsNone(g[1]["paralaxe_sigma"])  # sem paralaxe (núcleo de galáxia)

    def test_gaia_usa_o_espelho_quando_a_esa_cai(self):
        urls = []

        def ler(url):
            urls.append(url)
            if "esac.esa.int" in url:
                raise OSError("timeout")
            return json.dumps({"data": []}).encode()

        self.assertEqual(ficha.gaia(1.0, 2.0, ler), [])
        self.assertIn("uni-heidelberg", urls[1])
        self.assertIn("gaia.dr3lite", urllib.parse.unquote_plus(urls[1]))

    def test_gaia_sem_nenhum_servidor_e_falha(self):
        def cai(url):
            raise OSError("timeout")

        with self.assertRaises(OSError):
            ficha.gaia(1.0, 2.0, cai)

    def test_skybot_com_erro_sobe(self):
        # fim de 11/2026: o SkyBoT respondia o erro interno com HTTP 200
        erro = b"SkyBoT asteroid conesearch -> numIntAstromJ2000_para[1]: computeEphemeris:\nProgram received signal SIGBUS"
        with self.assertRaises(ValueError):
            ficha.skybot(1.0, 2.0, 61338.5, lambda url: erro)

    def test_skybot_linha_valida(self):
        linha = b"184591 | 2005 QD126 | 22 33 32.7506 | -09 16 45.831 | MB>Outer | 21.6 | 0.5 | 18.4"
        self.assertEqual(len(ficha.skybot(1.0, 2.0, 61338.5, lambda url: linha)), 1)

    def test_jpl_acha_o_asteroide(self):
        resp = {
            "n_first_pass": 4555,
            "fields_first": ["Object name", "RA", "Dec", "dRA", "dDec", 'Dist. from center Norm (")', "Visual magnitude (V)"],
            "data_first_pass": [["184591 (2005 QD126)", "22:33:32.75", "-09 16'48.5\"", "-6.5", "-17.2", "18.40", "21.6"]],
        }
        r = ficha.jpl_asteroides(338.38831, -9.27537, 61341.17, lambda url: json.dumps(resp).encode())
        self.assertEqual(len(r), 1)
        self.assertIn("2005 QD126", r[0])

    def test_jpl_longe_nao_conta(self):
        resp = {
            "n_first_pass": 1,
            "fields_first": ["n", "r", "d", "x", "y", 'Dist. from center Norm (")'],
            "data_first_pass": [["X", "0", "0", "0", "0", "500"]],
        }
        self.assertEqual(ficha.jpl_asteroides(1.0, 2.0, 61338.5, lambda url: json.dumps(resp).encode()), [])

    def test_jpl_erro_sobe(self):
        with self.assertRaises(ValueError):
            ficha.jpl_asteroides(1.0, 2.0, 61338.5, lambda url: b'{"code":"400","message":"x"}')

    def test_asteroides_cai_na_jpl(self):
        def quebra(ra, dec, mjd):
            raise ValueError("SkyBoT respondeu com erro")

        self.assertEqual(ficha.asteroides(1, 2, 3, quebra, lambda ra, dec, mjd: ["X | JPL"]), ["X | JPL"])

    def test_angulo_jpl(self):
        self.assertEqual(ficha._jpl_angulo(338.38831, True), "22-33-33.19")
        self.assertEqual(ficha._jpl_angulo(-9.27537, False), "-09-16-31.33")

    def test_skybot_vazio_e_nenhum(self):
        self.assertEqual(ficha.skybot(1.0, 2.0, 61338.5, lambda url: b""), [])

    def test_ned_pega_galaxia_com_redshift(self):
        tab = (
            b"cabecalho\nNo.\tObject Name\tRA\tDEC\tType\tVelocity\tRedshift\tRedshift Flag\t"
            b"Magnitude and Filter\tSeparation\n"
            b"1\tSTAR X\t1\t2\t*\t\t\t\t\t0.01\n"
            b"2\tWISEA J1\t1\t2\tG\t15828\t0.052798\tSLS\t\t0.022\n"
        )
        self.assertEqual(ficha.ned_hospedeira(1.0, 2.0, lambda url: tab), {"nome": "WISEA J1", "z": 0.052798, "sep": 1.3})


if __name__ == "__main__":
    unittest.main()
