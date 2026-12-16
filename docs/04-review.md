# 04. 검토 (ecc:security-reviewer 서브에이전트, 2026-12-16)

| # | 심각도 | 내용 | 조치 |
|---|---|---|---|
| 1 | HIGH | playbook `hosts:`가 alert 라벨로 구성(호스트 패턴 주입) | 선행 검증 play(정규식 assert), EDA 리스너 127.0.0.1 바인딩 |
| 2 | HIGH | `command` 문자열 템플릿 인자 주입 | `argv:` 리스트 + assert 정규식 |
| 3 | HIGH | block_ip 보호 대역 누락·IP 형식 미검증 | `ipaddr('public')` assert, argv, admin_ips 제외 |
| 4 | MEDIUM | Guard IP 검사 불완전(::ffff, 169.254 등), src_ip 누락 허용 | `is_protected_ip` 정규화·확장, block_ip에 src_ip 필수 |
| 5 | MEDIUM | `-e k=v` 문자열 결합 | argv + JSON vars, 값 정규식 검증 |
| 6 | MEDIUM | 라벨 변조로 쿨다운 회피, cooldown>60 무시 | 전체 시간당 상한 추가, cooldown 60 상한 |
| 7 | MEDIUM | API 무인증 | 선택 토큰(`INCIDENTS_API_TOKEN`), payload 제거 |
| 8 | LOW | LLM_BASE_URL 스킴 미검증 | https만 허용, 프롬프트 필드 길이 제한 |
| 9 | LOW | persist가 매번 DDL 실행 | 미조치 — 데모용, 운영 시 마이그레이션 분리 권장 |
| 10 | LOW | DB 오류 무로그 | 오류 이름만 로그(DSN 제외) |
| 11 | LOW | Wazuh white_list 없음 | white_list 추가 |

결과: CRITICAL 0, HIGH 3건 전부 조치 → 통과. 시크릿 커밋 없음. 미조치 1건(#9)은 운영 전환 시 과제.
