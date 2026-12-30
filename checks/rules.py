r"""Everything the check looks for, in one list. To add a rule, add one entry here.

    Rule("acme-key", "Acme API key", "Acme API 키",
         r"\b(acme_[A-Za-z0-9]{32})\b",
         finds=["acme" + "_" + "aB3d" * 8],
         skips=["acme_short"]),

In order: a short id, the plain name in English and in Korean, and the pattern.
Then `finds`, made-up values the rule must catch, and `skips`, values that only
look similar. tests/test_rules.py tries them all, so there is no test to write.

- The part of the pattern in (parentheses) is the value. Without any, it's the whole match.
- Values are hidden in every report. Only add secret=False for things people have
  to see to judge, like an address or a folder path.
- Never put a real key here, not even an old one. Build made-up ones from pieces,
  "acme" + "_" + ..., so this file doesn't look like a leak to other scanners.
- allow is a pattern for harmless values, like noreply@ addresses.

CONTRIBUTING.md walks through it step by step.
Under the flow: scan.py looks for what's listed here. (Map: checks/README.md)
"""
from typing import NamedTuple, Optional, Sequence


class Rule(NamedTuple):
    id: str
    en: str
    ko: str
    pattern: str
    finds: Sequence[str]
    skips: Sequence[str] = ()
    secret: bool = True
    allow: Optional[str] = None


RULES = [
    Rule("private-key", "private key", "개인 키",
         r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
         finds=["-----BEGIN RSA " + "PRIVATE KEY-----"],
         skips=["-----BEGIN " + "PUBLIC KEY-----"]),
    Rule("aws-access-key", "AWS access key", "AWS 접근 키",
         r"\b((?:AKIA|ASIA)[0-9A-Z]{16})\b",
         finds=["AKIA" + "ABCDEFGHIJKLMNOP"]),
    Rule("github-token", "GitHub token", "GitHub 토큰",
         r"\b((?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})\b",
         finds=["ghp" + "_" + "A1b2C3d4" * 5, "github" + "_pat_" + "A1b2C3d4" * 8],
         skips=["ghp_short"]),
    Rule("anthropic-key", "Anthropic API key", "Anthropic API 키",
         r"\b(sk-ant-[A-Za-z0-9_\-]{20,})",
         finds=["sk-" + "ant-api03-" + "x" * 30]),
    Rule("openrouter-key", "OpenRouter API key", "OpenRouter API 키",
         r"\b(sk-or-[A-Za-z0-9_\-]{20,})",
         finds=["sk-" + "or-v1-" + "ab12" * 16]),
    # DeepSeek, Qwen and a few others share this shape (sk- and 32 hex characters),
    # so say "AI service" rather than send someone to the wrong site to turn it off.
    Rule("ai-service-key", "AI service API key", "AI 서비스 API 키",
         r"\b(sk-[0-9a-f]{32})(?![A-Za-z0-9_\-])",
         finds=["sk-" + "ab12" * 8]),
    Rule("openai-key", "OpenAI API key", "OpenAI API 키",
         r"\b(sk-(?!ant-|or-|[0-9a-f]{32}(?![A-Za-z0-9_\-]))(?:proj-)?[A-Za-z0-9_\-]{20,})",
         finds=["sk-" + "proj-" + "aB3_" * 12, "sk-" + "aB3d" * 12],
         skips=["ask-me-anything-about-this-little-project"]),
    # Google AI Studio has made keys that start with "AQ." since mid-2026; older ones start with "AIza".
    Rule("google-api-key", "Google API key", "Google API 키",
         r"(?<![A-Za-z0-9_\-])(AIza[0-9A-Za-z_\-]{35}|AQ\.[0-9A-Za-z_\-]{40,})(?![A-Za-z0-9_\-])",
         finds=["AIza" + "Sy" + "k9Q" * 11, "AQ" + "." + "Ab8RN6" + "k9Q_" * 11],
         skips=["FAQ." + "x" * 60]),
    # Supabase's publishable key is made to be public.
    Rule("supabase-key", "Supabase secret key", "Supabase 비밀 키",
         r"\b(sb_secret_[A-Za-z0-9_\-]{20,}|sbp_[0-9a-f]{40})",
         finds=["sb_" + "secret_" + "aB3d" * 5 + "Zz" + "_" + "1f2e3d4c", "sbp" + "_" + "ab12" * 10],
         skips=["sb_" + "publishable_" + "aB3d" * 7]),
    Rule("huggingface-token", "Hugging Face token", "Hugging Face 토큰",
         r"\b(hf_[A-Za-z0-9]{30,})\b",
         finds=["hf" + "_" + "aBcD" * 8 + "Ef"],
         skips=["hf_hub_download"]),
    Rule("groq-key", "Groq API key", "Groq API 키",
         r"\b(gsk_[A-Za-z0-9]{40,})\b",
         finds=["gsk" + "_" + "aB3d" * 13],
         skips=["gsk_short"]),
    Rule("xai-key", "xAI API key", "xAI API 키",
         r"\b(xai-[A-Za-z0-9]{40,})\b",
         finds=["xai" + "-" + "aB3d" * 20],
         skips=["xai-sdk-python"]),
    Rule("npm-token", "npm token", "npm 토큰",
         r"\b(npm_[A-Za-z0-9]{36})\b",
         finds=["npm" + "_" + "aB3d" * 9],
         skips=["npm_config_registry"]),
    Rule("gitlab-token", "GitLab token", "GitLab 토큰",
         r"\b(glpat-[A-Za-z0-9_\-]{20,})",
         finds=["glpat" + "-" + "aB3d" * 5],
         skips=["glpat-short"]),
    Rule("sendgrid-key", "SendGrid API key", "SendGrid API 키",
         r"\b(SG\.[A-Za-z0-9_\-]{22}\.[A-Za-z0-9_\-]{43})",
         finds=["SG" + "." + "aB3d" * 5 + "Zz" + "." + "aB3d" * 10 + "Xyz"]),
    Rule("slack-token", "Slack token", "Slack 토큰",
         r"\b(xox[abposr]-[A-Za-z0-9\-]{10,})",
         finds=["xoxb" + "-" + "1234567890" + "-aB3d"]),
    # Anyone who has one of these addresses can post to the channel, so its last part is a secret.
    Rule("webhook-url", "Discord or Slack webhook address", "디스코드·Slack 웹훅 주소",
         r"(?:\bdiscord(?:app)?\.com/api/(?:v\d+/)?webhooks/\d+/|\bhooks\.slack\.com/(?:services|workflows|triggers)/)"
         r"([A-Za-z0-9_\-/]{20,})",
         finds=["https://discord" + ".com/api/webhooks/" + "123456789012345678/" + "aB3d" * 17,
                "https://hooks.slack" + ".com/services/" + "T0AB12CD3/B0AB12CD3/" + "aB3d" * 6],
         skips=["https://hooks.slack.com/services/", "https://discord.com/api/webhooks/"]),
    Rule("stripe-key", "Stripe live key", "Stripe 실결제 키",
         r"\b((?:sk|rk)_live_[A-Za-z0-9]{20,})",
         finds=["sk" + "_live_" + "51Hq" + "Z9y" * 8]),
    Rule("stripe-test-key", "Stripe test key", "Stripe 테스트 키",
         r"\b((?:sk|rk)_test_[A-Za-z0-9]{20,})",
         finds=["sk" + "_test_" + "51Hq" + "Z9y" * 8]),
    Rule("telegram-bot-token", "Telegram bot token", "텔레그램 봇 토큰",
         r"\b(\d{8,10}:[A-Za-z0-9_\-]{35})\b",
         finds=["123456789" + ":" + "AAH" + "b" * 32]),
    Rule("jwt", "JSON web token", "JSON 웹 토큰",
         r"\b(eyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,})",
         finds=["eyJ" + "hbGciOiJIUzI1" + ".eyJ" + "zdWIiOiIxMjM0" + "." + "aB3d" * 4]),
    Rule("url-credentials", "password inside a web address", "웹 주소 안의 비밀번호",
         r"[a-z][a-z0-9+.\-]*://[^/\s:@]+:([^/\s:@]{4,})@",
         finds=["postgres://" + "app:" + "hunter2hunter2" + "@localhost/db"],
         skips=["postgres://localhost:5432/db"]),
    Rule("assigned-secret", "password or secret in the code", "코드에 적힌 비밀번호나 비밀값",
         r"""(?i)\b[\w.\-]*(?:api[_\-]?key|secret|token|passwd|password)[\w.\-]*\s*[:=]\s*["']([^"'\s$<{]{8,})["']""",
         finds=["api_key = " + "'hunter2hunter2'"],
         skips=["api_key = ''", "password = '$DB_PASSWORD'"]),
    Rule("private-ip", "private network address", "내부 네트워크 주소",
         r"\b((?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d{1,3}\.\d{1,3})\b",
         finds=["192.168." + "0.12", "100.101." + "102.103"],
         skips=["8.8.8.8", "1.2.3"], secret=False),
    Rule("home-path", "folder path with your username", "사용자 이름이 보이는 폴더 경로",
         r"(/Users/[^/\s\"'`]+/|/home/[^/\s\"'`]+/|[A-Za-z]:\\\\?Users\\\\?[^\\\s\"'`]+)",
         finds=["/Users/" + "mina/app", "/home/" + "mina/app", "C:\\Users\\" + "mina\\app"],
         skips=["/Users/you/project"], secret=False,
         allow=r"(?i)/(Users|home)/(you|user|username|me|runner|<[^>]+>|\$\w+|\{[^}]+\})/"),
    Rule("email", "email address", "이메일 주소",
         r"\b([A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,})\b",
         finds=["someone" + "@acme-corp.io"],
         skips=["noreply@acme-corp.io", "you@example.com"], secret=False,
         allow=r"(?i)(noreply|no-reply)@|@(example\.(com|org|net)|users\.noreply\.github\.com|localhost)$"
               r"|\.(test|example|invalid|localhost)$"),
    # Phone numbers: +country style, Korean mobiles, and (415) 555-0134 / 415-555-0134 style.
    # Obvious placeholders are fine: 555 numbers and runs of one digit.
    Rule("phone-number", "phone number", "전화번호",
         r"(?<![\w.\-+])(\+\d{1,3}[ .\-]?\(?\d{1,4}\)?[ .\-]\d{3,4}[ .\-]\d{3,4}"
         r"|01[016789][ .\-]?\d{3,4}[ .\-]?\d{4}|0\d{1,2}-\d{3,4}-\d{4}"
         r"|\(\d{3}\) ?\d{3}[\-.]\d{4}|\d{3}[\-.]\d{3}[\-.]\d{4})(?![\w.\-])",
         finds=["010-" + "4821-" + "7730", "+1 " + "415-" + "867-" + "5309"],
         skips=["(415) 555-0134", "010-0000-0000", "2026-12-12"], secret=False,
         allow=r"(?:^|\D)555\D?01\d\d|(\d)(?:\D?\1){6,}"),
]

# Files that are private because of what they are: name or pattern, then the plain name in
# English and Korean. The clean copy leaves all of these behind by itself.
RISKY_FILES = [
    (".env", "environment file", "환경 설정 파일"),
    (".env.*", "environment file", "환경 설정 파일"),
    ("*.pem", "key or certificate", "키나 인증서"),
    ("*.key", "key file", "키 파일"),
    ("*.p12", "key bundle", "키 묶음"),
    ("*.pfx", "key bundle", "키 묶음"),
    ("id_rsa", "SSH private key", "SSH 개인 키"),
    ("id_ed25519", "SSH private key", "SSH 개인 키"),
    ("id_ecdsa", "SSH private key", "SSH 개인 키"),
    ("credentials.json", "credentials file", "로그인 정보 파일"),
    ("service-account*.json", "cloud service account", "클라우드 서비스 계정"),
    (".npmrc", "npm config (may hold a token)", "npm 설정(토큰이 있을 수 있어요)"),
    (".pypirc", "PyPI config (may hold a token)", "PyPI 설정(토큰이 있을 수 있어요)"),
    ("*.sqlite", "database file", "데이터베이스 파일"),
    ("*.sqlite3", "database file", "데이터베이스 파일"),
    ("*.db", "database file", "데이터베이스 파일"),
    (".netrc", "login file", "로그인 파일"),
]

# Plain names in Korean, for words.py.
KO_NAMES = {r.en: r.ko for r in RULES}
KO_NAMES.update({en: ko for _, en, ko in RISKY_FILES})
