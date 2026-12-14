"""Run manually: python -m unittest backend.tests_ldap_env (not executed here)."""

import tempfile
import unittest
from pathlib import Path

from backend.ldap_env import build_config, domain_root, parse_env_file


class LdapEnvContract(unittest.TestCase):
    def write_env(self, body):
        handle = tempfile.NamedTemporaryFile("w", suffix=".env", delete=False, encoding="utf-8")
        handle.write(body)
        handle.close()
        self.addCleanup(lambda: Path(handle.name).unlink(missing_ok=True))
        return Path(handle.name)

    def test_parse_deployment_env_file(self):
        path = self.write_env(
            "# directory access\n"
            "LDAP_SERVER = 'dc.example.test'\n"
            'LDAP_Bind_DN = "CN=svc,OU=AD,DC=example,DC=com"\n'
            "LDAP_Bind_DN_PASSWORD = 'secret'\n"
            'LDAP_Base_DN = ["OU=A,DC=example,DC=com","OU=B,DC=example,DC=com"]\n'
        )
        values = parse_env_file(path)
        self.assertEqual(values["LDAP_SERVER"], "dc.example.test")
        self.assertEqual(values["LDAP_Bind_DN"], "CN=svc,OU=AD,DC=example,DC=com")
        self.assertEqual(values["LDAP_Bind_DN_PASSWORD"], "secret")
        self.assertEqual(values["LDAP_Base_DN"], ["OU=A,DC=example,DC=com", "OU=B,DC=example,DC=com"])

    def test_domain_root_of_multiple_bases(self):
        self.assertEqual(domain_root(["OU=Staff,OU=Group,DC=example,DC=com",
                                      "CN=Group,OU=Other,DC=example,DC=com"]), "DC=example,DC=com")
        self.assertEqual(domain_root(["OU=A,DC=example,DC=com"]), "DC=example,DC=com")
        self.assertEqual(domain_root(["OU=A,DC=one", "OU=B,DC=two"]), "")

    def test_build_config_maps_every_field(self):
        values = {"LDAP_SERVER": "10.0.0.1", "LDAP_Bind_DN": "CN=svc,DC=example,DC=com",
                  "LDAP_Bind_DN_PASSWORD": "secret",
                  "LDAP_Base_DN": ["OU=A,DC=example,DC=com", "OU=B,DC=example,DC=com"]}
        config = build_config(values)
        self.assertEqual(config["ldap_open"], "open")
        self.assertEqual(config["ldap_host"], "10.0.0.1")
        self.assertEqual(config["ldap_port"], 389)
        self.assertEqual(config["ldap_user_dn"], "CN=svc,DC=example,DC=com")
        self.assertEqual(config["ldap_password"], "secret")
        self.assertEqual(config["ldap_base_dn"], "DC=example,DC=com")
        self.assertEqual(config["ldap_login_attr"], "mail")

    def test_build_config_keeps_single_base_and_secure_defaults(self):
        config = build_config({"LDAP_SERVER": "ldaps://dc.example.test", "LDAP_Bind_DN": "CN=svc",
                               "LDAP_Bind_DN_PASSWORD": "secret", "LDAP_Base_DN": "OU=Users,DC=example,DC=com"})
        self.assertEqual(config["ldap_host"], "ldaps://dc.example.test")
        self.assertEqual(config["ldap_port"], 636)
        self.assertEqual(config["ldap_base_dn"], "OU=Users,DC=example,DC=com")

    def test_build_config_requires_complete_credentials(self):
        self.assertIsNone(build_config({"LDAP_SERVER": "10.0.0.1", "LDAP_Bind_DN": "CN=svc"}))
        self.assertIsNone(build_config({}))

    def test_login_attribute_must_be_supported(self):
        values = {"LDAP_SERVER": "10.0.0.1", "LDAP_Bind_DN": "CN=svc",
                  "LDAP_Bind_DN_PASSWORD": "secret", "LDAP_Login_Attr": "phone"}
        self.assertEqual(build_config(values)["ldap_login_attr"], "mail")
        values["LDAP_Login_Attr"] = "userPrincipalName"
        self.assertEqual(build_config(values)["ldap_login_attr"], "userPrincipalName")


if __name__ == "__main__":
    unittest.main()
