# Self-Healing Ops 시뮬레이션 리포트

- 사건 9건 / 탐지 9건 / 자동 복구 9건 / 예측 탐지 4건
- 평균 예측 선행 시간 93.0분, 평균 자동 MTTR 2.6분 (수동 기준 30분 가정)

| 분야 | 장애 | 탐지(분) | 선행(분) | 조치 | 상태 | RCA |
|---|---|---|---|---|---|---|
| server | 디스크 고갈 예측 | 168 | 244 | `playbooks/disk_cleanup.yml` | ✅ 복구 | 로그/임시 파일 누적 증가 |
| server | 서비스 다운 | 301 | - | `playbooks/service_restart.yml` | ✅ 복구 | 프로세스 크래시 또는 의존성 장애 |
| network | 링크 플랩 | 200 | 60 | `playbooks/interface_reset.yml` | ✅ 복구 | 광모듈/케이블 불량 또는 포트 오류 |
| network | 지연 증가 | 361 | 60 | `playbooks/route_failover.yml` | ✅ 복구 | 경로 혼잡 또는 상위 회선 품질 저하 |
| kubernetes | OOMKilled | 330 | - | `playbooks/k8s_rollback.yml` | ✅ 복구 | 메모리 limit 부족 또는 누수(최근 배포 의심) |
| kubernetes | CrashLoopBackOff | 341 | - | `playbooks/k8s_rollback.yml` | ✅ 복구 | 기동 실패(설정 오류·의존성 연결 실패) |
| security | SSH 무차별 대입 | 220 | - | `playbooks/block_ip.yml` | ✅ 복구 | 외부 자동화 공격(자격 증명 대입) |
| security | 컨테이너 이상 행위(Falco) | 350 | - | `playbooks/isolate_pod.yml` | ✅ 복구 | 컨테이너 내 비정상 셸 실행(침해 가능성) |
| ai | 다변량 이상 탐지(Isolation Forest) | 382 | 8 | `playbooks/scale_out.yml` | ✅ 복구 | 부하 급증으로 인한 CPU·지연·오류 동시 상승 |
