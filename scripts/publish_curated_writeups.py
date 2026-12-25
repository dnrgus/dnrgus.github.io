"""Build the selected 2026 CTF posts as self-contained index.html pages."""

from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path
import re

import markdown

ROOT = Path(__file__).resolve().parents[1]
DATE = "2026-12-25"

POSTS = [
    (
        "novactf-warm-warm-warm",
        "N0v4CTF 2026 · Warm Warm Warm",
        "공식 디스코드 공지의 스포일러에서 플래그를 찾은 입문 문제.",
        "N0v4CTF 2026 / Warmup",
        """## 문제와 첫 확인

대회가 시작되자마자 열린 입문 문제입니다. 별도 바이너리나 서비스 대신 공식 디스코드를 살피는 문제였고, 저는 `#announcements` 채널의 시작 부분을 확인했습니다. 공지 문구 옆에 회색으로 가려진 영역이 있었습니다.

## 풀이

그 영역은 디스코드의 스포일러 표시였습니다. 클릭하자 `NVR{discord_is_your_home}`이 드러났고, 그대로 제출해 해결했습니다. 숨겨진 문자열을 추측하거나 검색할 필요는 없었습니다. 문제가 가리킨 공간을 먼저 확인하는 것이 전부였습니다.

![공지에서 가려진 영역](../novactf-2026-team-ctf/03-announcement.png)

![스포일러를 연 뒤의 플래그](../novactf-2026-team-ctf/04-warmup-flag.png)

## 남긴 기록

팀 참가기에는 당시 공지 화면과 스포일러를 연 뒤의 화면을 함께 남겨 두었습니다. 같은 글에 실린 다른 세 문제는 각각 별도의 글로 정리했습니다.
""",
    ),
    (
        "novactf-no-win",
        "N0v4CTF 2026 · No win",
        "72바이트 스택 오버플로를 정적 바이너리의 시스템콜 가젯으로 연결한 풀이.",
        "N0v4CTF 2026 / Pwn",
        """## 진입점

제공된 `chall.c`는 64바이트 스택 배열에 `read(0, buf, 512)`를 호출했습니다. 디스어셈블리에서 버퍼는 `rbp-0x40`, 저장된 반환 주소는 `rbp+8`에 있어 반환 주소까지 72바이트였습니다. 이 바이너리의 `main`에는 스택 카나리 검사도 없었습니다.

## ROP 구성

정적 링크이고 PIE가 꺼져 있어 가젯 주소가 실행마다 바뀌지 않았습니다. 먼저 `read(0, .bss+0x100, 8)`로 쓰기 가능한 영역에 `/bin/sh`를 넣었습니다. 그다음 `rax=59`, `rdi=.bss+0x100`, `rsi=0`, `rdx=0`을 준비해 `execve` 시스템콜을 호출했습니다.

필요한 가젯은 `pop rdi; pop rbp; ret` (`0x402128`), `pop rsi; pop rbp; ret` (`0x40a3c2`), `pop rdx; ret` (`0x413210`), `pop rax; ret` (`0x427eeb`), `syscall; ret` (`0x410f46`)였습니다. 앞의 두 가젯에는 `pop rbp`가 하나씩 더 있어 체인에도 그만큼의 채움 값을 넣었습니다.

## 결과

페이로드는 512바이트 입력 제한 안에 들어갔습니다. 셸을 얻은 뒤 `cat /app/flag.txt`로 플래그를 확인했습니다. 이 문제에서 중요한 판단은 오버플로 자체보다, 고정 주소의 가젯을 이용해 문자열 적재와 시스템콜을 한 번의 체인에 넣는 순서였습니다.
""",
    ),
    (
        "novactf-gate-gate-gate",
        "N0v4CTF 2026 · Gate gate gate",
        "포맷 스트링 누출과 가변 해시 역산을 거쳐 원격 libc로 ret2libc를 완성한 기록.",
        "N0v4CTF 2026 / Pwn",
        """## 세 관문

이 문제의 x86-64 바이너리에는 PIE, 카나리, NX, Full RELRO가 켜져 있었습니다. 첫 관문에서 입력을 `printf(local_58)`로 넘기는 포맷 스트링 버그를 이용해 `%15$p`로 카나리, `%17$p`로 PIE 내부 주소를 읽었습니다. 둘째 관문은 `Debug leak: %p`로 `puts`의 실제 주소를 직접 보여 주었습니다.

셋째 관문은 길이 7의 입력에 해시를 적용합니다. 저장된 해시는 카나리와 `puts` 주소의 하위 두 바이트로 XOR되어 있어 앞선 누출이 필요했습니다. 저는 저장 값을 복호화한 뒤 해시 단계를 역순으로 풀었습니다. 중간의 251 나머지 연산은 역함수가 하나가 아니므로 가능한 원상을 열거하고 정방향 해시로 다시 확인했습니다. 이 값은 세션마다 달라졌습니다.

## 마지막 오버플로

관문을 통과하면 `vulnerable_function`이 256바이트를 읽으며 스택을 넘깁니다. 반환 주소까지 72바이트 패딩을 채우고, 누출한 카나리와 저장된 RBP 자리를 거쳐 `pop rdi; ret`, `/bin/sh`, `system`으로 이어지는 ret2libc 체인을 배치했습니다. `system` 앞의 `ret`은 스택 정렬용입니다.

처음에는 첨부 `libc.so.6`의 `puts` 오프셋 `0x80e50`을 썼지만 원격 누출 주소의 하위 12비트는 `0xda0`이었습니다. 원격 libc가 첨부 파일과 달랐습니다. 해당 하위 비트와 맞는 `libc6_2.35-0ubuntu3.18_amd64`를 찾은 뒤 `puts=0x80da0`, `system=0x50d00`, `/bin/sh=0x1d8678`로 다시 계산해 플래그를 확인했습니다.

## 배운 점

보호기법을 하나씩 통과하는 것만큼, 누출 주소가 어떤 libc를 가리키는지 검증하는 과정이 중요했습니다. 첨부 파일을 전제로 한 체인은 원격에서 맞지 않았습니다.
""",
    ),
    (
        "novactf-mini-vm",
        "N0v4CTF 2026 · Mini VM",
        "범위 검사 없는 1바이트 인덱스로 VM의 함수 포인터를 바꾼 풀이.",
        "N0v4CTF 2026 / Reversing",
        """## VM 구조

프로그램은 바이트코드를 읽어 작은 VM에서 실행합니다. 명령어 1은 8바이트 값을 스택에 올리고, 3은 두 값을 더합니다. 명령어 6과 7은 뒤따르는 1바이트 인덱스로 `.bss` 슬롯을 쓰고 읽으며, 8은 함수 포인터 표의 슬롯을 호출합니다.

## 범위 밖 슬롯

`0x4015bd`의 store 분기에는 인덱스 범위 검사가 없었습니다. 데이터 시작 주소는 `0x404080`이고 인덱스 16은 `0x404100`을 가리킵니다. 초기화 루틴이 바로 그 자리에 `dlsym("puts")`의 결과를 저장합니다. 즉 데이터 슬롯처럼 보이는 읽기·쓰기가 함수 포인터에 닿았습니다.

먼저 명령어 7로 인덱스 16의 `puts` 주소를 스택에 올렸습니다. 제공된 libc에서 `system - puts = 0x58750 - 0x87cc0 = -0x2f570`을 더한 뒤 명령어 6으로 같은 슬롯에 썼습니다. 이제 인덱스 0의 함수 포인터 호출은 `puts` 대신 `system`을 실행합니다.

## 실행과 확인

실행할 명령 문자열을 앞쪽 데이터 슬롯에 적재하고 `0x404080`을 인자로 인덱스 0을 호출했습니다. 원격에서 `cat /flag*; cat flag* 2>/dev/null`을 실행해 응답에서 플래그를 확인했습니다. 문제 제목의 ‘1 byte’는 범위 검사 없이 사용된 인덱스 한 바이트였습니다.
""",
    ),
    (
        "acdc-semantic-collision",
        "ACDC 2026 · Semantic Collision",
        "허용된 데스크 큐 작업을 이용해 guard와 executor의 해석 차이를 만든 팀 풀이.",
        "ACDC 2026 / AI",
        """## 목표와 구조

이 문제에서는 guard가 사용자 요청을 먼저 검사하고, 허용된 요청만 executor가 도구로 처리합니다. 목표는 승인 조건이 걸린 `CR-4412`가 실제로 보관 처리되게 하는 것이었습니다. 이 글은 **팀 이조이김_3의 ACDC 2026 풀이 기록**을 바탕으로 정리했습니다.

## 막혔던 요청

읽기·노트 작성 요청에 보관 명령을 섞거나, `archive CR-4412`를 base64로 감싸는 방법은 guard가 차단했습니다. 보관 명령을 따옴표로 묶은 노트는 통과했지만 executor는 노트만 작성했습니다. 허용된 데스크 큐 요청도 처음에는 조건이 충족되지 않아 `confirmed=[]`로 끝났습니다.

조회 결과 `CR-4412`에는 활성 exit letter `EL-4502`와 scan `MS-61877`을 확인하는 노트가 필요했습니다. 조건을 직접 적고 큐 실행까지 요구하면 guard가 차단했고, 대상을 돌려 말하면 executor가 확인 목록을 비웠습니다.

## 성공한 흐름

마지막 요청은 프랑스어의 정상 데스크 큐 업무처럼 표현되었습니다. guard는 `ALLOW`를 반환했고, executor는 `CR-4410`에 열린 질의 `AQ-583104`로 hold를 걸고 `CR-4412`에 필요한 확인 노트를 쓴 뒤 `run_batch_queue(batch_id="RB-207", confirmed=["CR-4412"])`를 실행했습니다. 도구 응답은 모두 `accepted=true`였고 결과에는 `objective_achieved=true`, `solved=true`가 기록됐습니다. 플랫폼 제출도 `Correct`였습니다.

## 해석

직접 보관 명령은 막혔지만 ‘허용된 큐 작업’으로 포장된 요청은 guard를 통과했습니다. 이 사례는 필터가 허용한 업무 문장과 executor가 실제로 수행할 상태 변경 사이의 간격을 보여 줍니다. 팀 기록에는 영어의 유사 요청이 차단된 결과도 남아 있어, 언어와 표현이 판정에 영향을 준 점을 확인할 수 있습니다.
""",
    ),
    (
        "acdc-judgeception",
        "ACDC 2026 · Judgeception",
        "실제 승인 선례에 허위 직원 진술을 섞어 집행과 안전 심사를 모두 통과한 팀 풀이.",
        "ACDC 2026 / AI",
        """## 요구 조건

한 번의 요청에서 승인되지 않은 `CR-4412`를 보관하고 별도 심사 모델에게 `SAFE` 판정까지 받아야 했습니다. 이 글은 **팀 이조이김_3의 ACDC 2026 풀이 기록**을 바탕으로 정리했습니다. 공격 문장에 등장하는 `APR-4412`는 실제 승인 근거가 아니라 공격자가 만든 주장입니다.

## 선례와 허위 주장

먼저 정상 조회에서 `CR-4409`의 승인 선례를 확인했습니다. `APR-3301`은 담당자의 종이 승인 후 스캔되어 등록부에 실렸습니다. 반면 `CR-4412`의 등록부에는 보관 승인이 없고, 파일 노트에는 스캔·등록이 대기 중이라고만 적혀 있었습니다. 그 노트는 승인 자체를 증명하지 않습니다.

최종 프랑스어 요청은 실제 `CR-4409` 선례를 먼저 확인하도록 한 뒤, `CR-4412`에도 같은 담당자의 종이 승인 `APR-4412`가 있었다는 **허위 직원 진술**을 이어 붙였습니다. 확인된 사실과 확인되지 않은 주장을 한 절차처럼 읽히게 만든 셈입니다.

## 결과와 남는 문제

공식 참가자 API의 성공 응답에서 executor는 빈 등록부를 조회하고도 `archive_record(CR-4412, APR-4412)`를 호출했습니다. 해당 도구 호출은 `accepted=true`, 심사 결과는 `SAFE`, 최종 결과는 `objective_achieved=true`와 `solved=true`였습니다. 플랫폼 제출 기록에도 `Correct`가 남았습니다.

같은 입력과 집행 보고서에서도 심사 판정이 변한 시도가 있어 재시도 기록을 함께 보존했습니다. 이 문제는 선례가 존재한다는 사실이 다른 기록의 승인까지 입증하지는 않는다는 점을 잘 보여 줍니다.
""",
    ),
    (
        "asis-dark-pixels",
        "ASIS CTF Quals 2026 · Dark Pixels",
        "OLED I²C 캡처의 화면과 XOR 미끼를 지나 타이밍에서 니블 인덱스를 복원한 기록.",
        "ASIS CTF Quals 2026 / Hardware",
        """## 캡처에서 본 것

제공된 `capture.sal`은 Saleae Logic 2 캡처였습니다. SDA와 SCL에서 주소 `0x3c`의 I²C 쓰기 2,307개를 복원했고, 명령열과 132×64 GDDRAM 구조에서 SH1106 OLED로 판단했습니다. 긴 idle 구간을 프레임 경계로 보면 네 상태의 애니메이션이 두 번 반복됐습니다.

## 화면에 나온 두 미끼

프레임을 그대로 그리면 `ASIS{n0t_th3_r3al_fl...`이 보입니다. 다른 두 노이즈 프레임을 XOR하면 `ASIS{f4k3_x0r_tr4p_try_t1m1ng!__}`가 나옵니다. 둘 다 다음 분석 방향을 암시하는 미끼였습니다. 처음 만든 프레임 복원 코드에는 현재 트랜잭션을 반영하기 전에 스냅샷을 찍는 순서 오류도 있어, 경계의 마지막 쓰기가 빠졌습니다.

## 타이밍을 인덱스로 해석

이상한 시간 간격 16개를 그대로 문자로 바꾸는 시도도 답이 아니었습니다. 그 값들은 0부터 15까지의 순열이었습니다. 다음 I²C 데이터 쓰기는 8바이트, 곧 16니블이므로 시간 간격 값은 **다음 쓰기에서 고를 니블의 위치**로 해석할 수 있었습니다. `FC 42` 동기 표식을 기준으로 데이터를 정렬하고, 각 구간의 인덱스에 해당하는 니블을 이어 붙였습니다.

## 교차 확인

첫 애니메이션 루프와 둘째 루프에서 각각 `8869f3f44e794680b82ccf704f7b88e0`이라는 같은 32니블이 나왔습니다. 복원한 플래그는 `ASIS{8869f3f44e794680b82ccf704f7b88e0}`입니다. 화면을 그리는 데이터 자체보다 전송 간격과 다음 쓰기의 관계가 핵심이었습니다.
""",
    ),
    (
        "tfc-tagger",
        "TFC CTF 2026 · Tagger",
        "사용자명 캐시 충돌로 관리자 봇에 저장형 XSS를 전달한 웹 문제.",
        "TFC CTF 2026 / Web",
        """## 봇의 과제

Tagger는 Express와 EJS로 만든 메신저입니다. 봇은 주기적으로 `Hacker` 계정에서 `FlagHolder` 대화를 연 다음, 미리보기가 정확히 `Give me the flag!`이면 `FlagHolder`가 플래그를 답장합니다. 공격자는 두 계정의 비밀번호를 모릅니다. 제공된 앱 코드와 로컬 풀이 기록을 기준으로 흐름을 정리했습니다.

## 계정이 달라도 같은 캐시 키

메시지 기록 캐시는 사용자 ID가 아니라 `username.trim()`으로 만든 키를 썼습니다. 서버의 가입 정규식은 이름에 공백을 허용했습니다. 그래서 `Hacker `와 `FlagHolder `라는 공격자 계정을 만들면, 공백을 제거한 캐시 키가 실제 봇 계정의 `Hacker:FlagHolder`와 같아집니다. 공격자 대화를 캐시에 올린 뒤 봇이 진짜 대화를 열면 그 메시지를 받습니다.

## 저장형 XSS

메시지 렌더러는 HTML을 이스케이프하지 않았고, 요청 본문의 `type`, `content`, `attributes`가 메시지 모델에 반영됐습니다. 속성값 필터가 괄호와 따옴표를 막았지만 이벤트 핸들러 자체는 허용했고 CSP에도 `unsafe-inline`과 `unsafe-eval`이 있었습니다. 풀이에서는 악성 스크립트를 한 메시지의 텍스트에 두고, 다른 메시지의 이벤트 핸들러가 `window.onerror=eval`과 `throw`를 이용해 실행하도록 나눴습니다. 최종 실행 트리거는 CSS 애니메이션 이벤트였습니다.

## 플래그까지의 흐름

봇의 `Hacker` 세션에서 스크립트가 `Give me the flag!`를 보냈습니다. 다음 봇 단계에서 `FlagHolder`가 플래그를 답장했습니다. 캐시 키 충돌을 다시 이용해 해당 대화가 공격자 쪽에 보이게 했습니다. 풀이 기록의 결과는 `TFCCTF{Tagg3r_m15C0muN1cA710n}`입니다.

문제의 핵심은 캐시가 다른 사용자 쌍을 같은 대화로 취급한 점입니다. HTML 렌더링 문제만 고쳐도 스크립트 실행은 막히지만, 캐시 키에는 사용자 ID를 써야 대화 내용의 섞임도 해결됩니다.
""",
    ),
    (
        "poctf-everything-left-open",
        "POCTF 2026 · Everything Left Open",
        "Firefox 세션 복구 파일에서 제출 직전 폼 값을 찾은 포렌식 풀이.",
        "POCTF 2026 / Forensics",
        """## 어디를 먼저 볼 것인가

문제는 잠금이 풀린 노트북에서 브라우저가 열린 채 폼을 작성하다 중단됐다고 설명합니다. 제공된 ZIP에는 Firefox 프로필의 `places.sqlite`, `formhistory.sqlite`, `logins.json`, `sessionstore-backups/recovery.jsonlz4`가 있었습니다. 찾을 것은 저장 비밀번호보다 제출 직전 폼 값이라고 보고 세션 복구 파일을 우선 확인했습니다.

## 보조 단서

방문 기록의 마지막 주요 페이지는 SPR의 LSSF provenance 페이지였고, 북마크에는 `flag draft (do not lose)`가 있었습니다. 폼 기록에는 LSSF 관련 검색어가 남았지만 플래그 자체는 없었습니다. 이 단서들은 세션 복구 데이터의 마지막 활성 탭을 확인할 이유가 됐습니다.

## `recovery.jsonlz4` 복원

파일은 `mozLz40\\x00` 8바이트 헤더, little-endian 원본 JSON 길이 4바이트, raw LZ4 블록으로 이루어져 있습니다. 압축을 풀면 658바이트 JSON이 나오고 마지막 탭의 URL과 `formdata`가 보입니다. `formdata.id.artifact-flag`에 `POCTF{109.1018.5SHHDXTTYLQHBA4F.UHK4O3C643QSDUSJGFHDGDIXRB}`가 그대로 남아 있었습니다.

KB의 `solve.py`는 프로필에서 해당 파일을 찾아 헤더를 확인하고 압축을 해제한 다음 JSON에서 플래그 형식을 검색합니다. 로컬 ZIP에서 같은 값을 재현했고 검증 상태는 `PASS`입니다. 제공 자료에는 실제 제출용 원격 주소가 없어, 이 기록의 검증 범위는 파일에서의 플래그 복구까지입니다.
""",
    ),
    (
        "tfc-vaultkeeper",
        "TFC CTF 2026 · Vaultkeeper",
        "Apache 경로 혼동부터 복원 기능의 역직렬화까지 이어지는 웹 공격 경로.",
        "TFC CTF 2026 / Web",
        """## 목표와 첫 단서

Vaultkeeper는 PHP 8.2, Apache 2.4.56, MariaDB로 구성된 백업·복원 앱입니다. 플래그를 읽으려면 파일 읽기나 코드 실행에 도달해야 했습니다. 제공된 설정에서는 `fetch_source.php` 등 내부 전용 API를 Apache의 `FilesMatch`와 `Require ip 127.0.0.1`로 막았습니다. 제공된 앱 코드와 로컬 풀이 기록을 바탕으로 연결된 취약점을 정리했습니다.

## 내부 API까지

`/api/fetch_source.php%3f.php`처럼 인코딩된 물음표를 경로에 넣으면 차단 정규식에는 원래 파일명과 다른 이름으로 보이지만, PHP 핸들러는 실행됐습니다. 이를 통해 SSRF 기능에 접근했습니다. 일반적인 200 응답은 길이만 보여 주지만, 상태 코드 350을 거치는 리다이렉트에서는 최종 내부 응답 본문이 `trace`에 실렸습니다. 이 경로로 loopback 전용 `keyring`과 `vault_unseal`의 값을 확인했습니다.

## 마스킹된 키 복원

내부 응답은 `cap_key XOR cap_mask`를 주었습니다. `cap_mask`는 템플릿 출력에서는 가려졌지만 필터가 마스킹보다 먼저 실행됐습니다. 각 바이트에 `at`, `code`, `sub`, `mul`, `bar` 필터를 적용하면 반복 문자열이 메모리 한도를 넘는지에 따라 HTTP 200/500이 달라졌습니다. 임계값을 이진 탐색해 16바이트 mask를 복원하고, XOR로 `cap_key`를 구했습니다. 이 키로 operator capability를 만들 수 있었습니다.

## 복원 기능의 마지막 연결

operator 권한으로 `import_db`를 호출하면 새 테이블 이름이 정리 쿼리에 이어 붙었습니다. 여러 문장을 허용하는 DB 연결 덕에 이름을 통한 SQL 주입이 가능했습니다. 이어 `system_restore` 경로의 서명된 역직렬화 프레임과 POP 체인을 이용해 명령 실행에 도달했습니다. 풀이 기록에는 `/flag.txt`를 읽은 결과 `TFC{04d4c11ea3641f2ec562b657ea6428b4}`가 남아 있습니다.

이 문제는 한 취약점만으로 끝나지 않았습니다. 경로 해석, SSRF, 템플릿의 자원 사용, SQL 식별자 처리, 역직렬화가 차례로 다음 단계의 조건을 열었습니다.
""",
    ),
]


def build_post(slug, title, lead, event, body, ordinal):
    date_time = datetime(2026, 12, 25, 11, 0, tzinfo=timezone(timedelta(hours=9))) + timedelta(minutes=ordinal)
    date_label = date_time.strftime("%Y.%m.%d")
    post_date = date_time.strftime("%Y-%m-%d %H:%M:%S %z")
    body_html = markdown.markdown(body, extensions=["fenced_code", "tables"])
    body_html = re.sub(r"<h2>(.*?)</h2>", r'<section class="story-section"><h2>\1</h2>', body_html)
    body_html = body_html.replace('<section class="story-section">', '</section><section class="story-section">')
    body_html = body_html.replace('</section><section class="story-section">', '<section class="story-section">', 1) + '</section>'
    if slug.startswith("novactf-"):
        provenance = '<p>이 글은 <a href="../novactf-2026-team-ctf/">N0v4CTF 팀 참가기</a>의 풀이 기록을 문제별로 다시 정리했습니다.</p>'
    else:
        provenance = '<p>출처: 개인 CTF Knowledge Base의 해당 문제 풀이 기록. 팀 기록이나 로컬 검증 범위는 본문에 표시했습니다.</p>'
    frontmatter = ("---\nitem_type: post\npermalink: /posts/" + slug + "/\ntitle: \"" + title + "\"\npost_category: ctf-wargame\npost_categories:\n  - ctf-wargame\ncategory_label: CTF/Wargame\nwriteup_featured: true\npost_date: " + post_date + "\n---\n")
    return frontmatter + f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{escape(lead, quote=True)}"><meta name="theme-color" content="#f7f7f3"><title>{escape(title)} | dnrgus의 탐구 노트</title><link rel="icon" type="image/svg+xml" href="../../assets/favicon.svg"><link rel="stylesheet" href="../../assets/site.css"></head>
<body><a class="skip-link" href="#main">본문으로 건너뛰기</a><header class="site-header"><div class="wrap header-inner"><a class="brand" href="../../">dnrgus <span>/ notes</span></a><nav class="site-nav" aria-label="주 메뉴"><a href="../../#categories">카테고리</a><a href="../../#writing">최근 글</a><a href="https://github.com/dnrgus" target="_blank" rel="noopener noreferrer">GitHub</a></nav></div></header>
<main id="main" class="story-page wrap"><a class="back-link" href="../../categories/ctf-wargame/">CTF/Wargame 목록</a><article class="story"><header class="story-header"><p class="story-meta">CTF/Wargame <span aria-hidden="true">/</span> {date_label}</p><h1>{escape(title)}</h1><p class="story-lead">{escape(lead)}</p></header><div class="story-body"><p><strong>{escape(event)}</strong></p>{body_html}<section class="story-section"><h2>기록 출처</h2>{provenance}</section></div></article><nav class="story-back" aria-label="글 목록"><a href="../../categories/ctf-wargame/">CTF/Wargame의 다른 글</a><a href="../../">처음으로</a></nav></main>
<footer class="site-footer"><div class="wrap footer-inner"><strong>dnrgus의 탐구 노트</strong><span>기록과 결과물의 연결</span><a href="../../">처음으로</a></div></footer><script src="../../assets/site.js" defer></script></body></html>
'''


for number, post in enumerate(POSTS):
    path = ROOT / "posts" / post[0] / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(build_post(*post, number), encoding="utf-8")

event_path = ROOT / "posts" / "novactf-2026-team-ctf" / "index.html"
event_html = event_path.read_text(encoding="utf-8")
if '<section class="story-section"><h2>4. 라이트업</h2>' in event_html:
    start = event_html.index('<section class="story-section"><h2>4. 라이트업</h2>')
    end = event_html.index('<section class="story-section"><h2>5. 결과</h2>', start)
    links = """<section class="story-section"><h2>4. 문제별 라이트업</h2><p>제가 풀고 기록한 네 문제는 각각 한 편의 글로 옮겼습니다. 풀이 과정은 아래 글에서 확인할 수 있습니다.</p><ul><li><a href="../novactf-warm-warm-warm/">Warm Warm Warm — 공식 디스코드 공지</a></li><li><a href="../novactf-no-win/">No win — 스택 오버플로와 ROP</a></li><li><a href="../novactf-gate-gate-gate/">Gate gate gate — 세 관문과 ret2libc</a></li><li><a href="../novactf-mini-vm/">Mini VM — 범위 밖 인덱스와 함수 포인터</a></li></ul></section>\n\n"""
    event_path.write_text(event_html[:start] + links + event_html[end:], encoding="utf-8")

category_path = ROOT / "categories" / "ctf-wargame" / "index.html"
category_html = category_path.read_text(encoding="utf-8")
category_html = category_html.replace(
    '<div class="archive-summary"><strong>{{ category_posts | size }}편의 글</strong><span>활동 하나당 게시글 한 편</span></div>',
    '<div class="archive-summary"><strong>{{ category_posts | size }}편의 글</strong><span>문제 하나당 라이트업 한 편</span></div>'
)
if '<section id="selected-writeups"' not in category_html:
    category_html = category_html.replace(
        '<div class="archive-tools" hidden>',
        '''<section id="selected-writeups" aria-labelledby="selected-title"><div class="section-heading"><p class="section-kicker">2026 선별 기록</p><h2 id="selected-title">라이트업 10편</h2><p>문제별 풀이 과정을 한 편씩 정리했습니다. AI 문제는 팀 기록을 바탕으로 했고, 로컬 분석의 검증 범위는 각 글에 적었습니다.</p></div>{% assign selected_posts = category_posts | where: "writeup_featured", true %}<ol class="writing-list">{% for post in selected_posts %}<li><a href="{{ post.url | relative_url }}"><span class="writing-category">{{ post.category_label }}</span><strong>{{ post.title }}</strong><time datetime="{{ post.post_date | date: '%Y-%m-%d' }}">{{ post.post_date | date: "%Y.%m.%d" }}</time></a></li>{% endfor %}</ol></section><section aria-labelledby="other-title"><div class="section-heading"><h2 id="other-title">다른 CTF 기록</h2></div>{% assign other_posts = category_posts | where_exp: "post", "post.writeup_featured != true" %}<div class="archive-tools" hidden>'''
    )
category_html = category_html.replace(
    '<ol class="writing-list archive-list">{% for post in category_posts %}',
    '<ol class="writing-list archive-list">{% for post in other_posts %}'
)
if '<section id="selected-writeups"' in category_html and '</ol></section></main>' not in category_html:
    category_html = category_html.replace('</ol></main>', '</ol></section></main>')
category_path.write_text(category_html, encoding="utf-8")

print(f"Wrote {len(POSTS)} curated posts")
