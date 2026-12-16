# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: dashboard.spec.ts >> LLM re-analysis button shows a clear error when no key is configured
- Location: e2e/dashboard.spec.ts:39:1

# Error details

```
Error: expect(locator).toContainText(expected) failed

Locator: getByRole('alert')
Expected pattern: /LLM_API_KEY|LLM 호출 실패/
Error: strict mode violation: getByRole('alert') resolved to 2 elements:
    1) <div role="alert">LLM_API_KEY가 설정되지 않았습니다</div> aka getByText('LLM_API_KEY가 설정되지 않았습니다')
    2) <div role="alert" aria-live="assertive" id="__next-route-announcer__"></div> aka locator('[id="__next-route-announcer__"]')

Call log:
  - Expect "toContainText" getByRole('alert') with timeout 5000ms
  - waiting for getByRole('alert')

```

# Page snapshot

```yaml
- generic [active] [ref=e1]:
  - main [ref=e2]:
    - generic [ref=e3]:
      - generic [ref=e4]:
        - heading "Self-Healing Ops" [level=1] [ref=e5]
        - paragraph [ref=e6]: AIOps 장애 예측 · 자동 복구 대시보드
      - generic [ref=e7]:
        - generic [ref=e8]:
          - text: 데이터
          - generic [ref=e13]: 정적 시뮬레이션
        - generic [ref=e14]:
          - text: seed
          - generic [ref=e17]: "42"
    - region "핵심 지표" [ref=e18]:
      - generic [ref=e19]:
        - generic [ref=e20]: 자동 복구
        - generic [ref=e24]: 9/9
        - generic [ref=e28]: 100% 사람 개입 없음
      - generic [ref=e29]:
        - generic [ref=e30]: 장애 전 예측 탐지
        - generic [ref=e38]: 4건
        - generic [ref=e42]: 평균 93분 먼저 감지
      - generic [ref=e43]:
        - generic [ref=e44]: 평균 복구 시간
        - generic [ref=e48]: 2.6분
        - generic [ref=e52]: 수동 30분 가정 대비 약 12배 빠름
      - generic [ref=e53]:
        - generic [ref=e54]: 단축된 장애 시간
        - generic [ref=e58]: 247분
        - generic [ref=e62]: 수동 대응 대비 합계
      - generic [ref=e63]:
        - generic [ref=e64]: 실행 모드
        - generic [ref=e68]: dry-run
        - generic [ref=e72]: 허용목록·쿨다운·보호 IP 가드
    - heading "처리 흐름" [level=2] [ref=e73]
    - list "처리 흐름" [ref=e78]:
      - listitem [ref=e80]:
        - generic [ref=e84]: 1. 수집·탐지
        - text: Prometheus · Loki · Wazuh · Falco
      - listitem [ref=e89]:
        - generic [ref=e96]: 2. 알림 라우팅
        - text: Alertmanager webhook
      - listitem [ref=e101]:
        - generic [ref=e107]: 3. 룰 매칭
        - text: Event-Driven Ansible 룰북
      - listitem [ref=e112]:
        - generic [ref=e116]: 4. 자동 조치
        - text: Ansible · nftables · Argo CD
      - listitem [ref=e121]:
        - generic [ref=e126]: 5. 결과 리포트
        - text: KPI · RCA 초안(LLM)
    - heading "분야별 감지 → 자동 조치" [level=2] [ref=e127]
    - generic [ref=e133]:
      - generic [ref=e134]:
        - generic [ref=e135]:
          - text: 네트워크
          - generic [ref=e142]: 2/2 복구
        - generic [ref=e143]: 링크 플랩·지연 증가
        - generic [ref=e147]: 인터페이스 재설정 / 경로 전환
        - generic [ref=e152]:
          - generic [ref=e153]: FRRouting
          - generic [ref=e154]: Ansible
      - generic [ref=e155]:
        - generic [ref=e156]:
          - text: 서버
          - generic [ref=e161]: 2/2 복구
        - generic [ref=e162]: 디스크 고갈 예측·서비스 다운
        - generic [ref=e166]: 정리 playbook / 재시작
        - generic [ref=e171]:
          - generic [ref=e172]: Prometheus
          - generic [ref=e173]: Event-Driven Ansible
      - generic [ref=e174]:
        - generic [ref=e175]:
          - text: 쿠버네티스
          - generic [ref=e187]: 2/2 복구
        - generic [ref=e188]: OOMKilled·CrashLoop
        - generic [ref=e192]: 알림 + 롤백
        - generic [ref=e197]:
          - generic [ref=e198]: Argo CD
          - generic [ref=e199]: kube-state-metrics
      - generic [ref=e200]:
        - generic [ref=e201]:
          - text: 보안
          - generic [ref=e205]: 2/2 복구
        - generic [ref=e206]: SSH 무차별 대입·컨테이너 이상
        - generic [ref=e210]: 공격 IP 차단 / 파드 격리
        - generic [ref=e215]:
          - generic [ref=e216]: Wazuh
          - generic [ref=e217]: Falco
          - generic [ref=e218]: nftables
      - generic [ref=e219]:
        - generic [ref=e220]:
          - text: AI
          - generic [ref=e233]: 1/1 복구
        - generic [ref=e234]: Isolation Forest 이상 탐지
        - generic [ref=e238]: 원인 분석 초안 + 스케일 아웃
        - generic [ref=e243]:
          - generic [ref=e244]: scikit-learn
          - generic [ref=e245]: LLM(Groq)
    - heading "사건 탐색 · 감지부터 복구까지" [level=2] [ref=e246]
    - generic [ref=e250]:
      - tablist "사건 목록" [ref=e251]:
        - tab "디스크 고갈 예측 web-01:/var 복구" [selected] [ref=e252] [cursor=pointer]:
          - generic [ref=e257]:
            - text: 디스크 고갈 예측
            - generic [ref=e258]: web-01:/var
          - generic [ref=e259]: 복구
        - tab "서비스 다운 web-01:nginx 복구" [ref=e260] [cursor=pointer]:
          - generic [ref=e265]:
            - text: 서비스 다운
            - generic [ref=e266]: web-01:nginx
          - generic [ref=e267]: 복구
        - tab "링크 플랩 core-sw1:Gi0/1 복구" [ref=e268] [cursor=pointer]:
          - generic [ref=e275]:
            - text: 링크 플랩
            - generic [ref=e276]: core-sw1:Gi0/1
          - generic [ref=e277]: 복구
        - tab "지연 증가 wan-r1:eth0 복구" [ref=e278] [cursor=pointer]:
          - generic [ref=e285]:
            - text: 지연 증가
            - generic [ref=e286]: wan-r1:eth0
          - generic [ref=e287]: 복구
        - tab "OOMKilled prod/checkout-7c9d 복구" [ref=e288] [cursor=pointer]:
          - generic [ref=e300]:
            - text: OOMKilled
            - generic [ref=e301]: prod/checkout-7c9d
          - generic [ref=e302]: 복구
        - tab "CrashLoopBackOff prod/payments-5b8f 복구" [ref=e303] [cursor=pointer]:
          - generic [ref=e315]:
            - text: CrashLoopBackOff
            - generic [ref=e316]: prod/payments-5b8f
          - generic [ref=e317]: 복구
        - tab "SSH 무차별 대입 bastion-01 복구" [ref=e318] [cursor=pointer]:
          - generic [ref=e322]:
            - text: SSH 무차별 대입
            - generic [ref=e323]: bastion-01
          - generic [ref=e324]: 복구
        - tab "컨테이너 이상 행위(Falco) prod/web-6d4c 복구" [ref=e325] [cursor=pointer]:
          - generic [ref=e329]:
            - text: 컨테이너 이상 행위(Falco)
            - generic [ref=e330]: prod/web-6d4c
          - generic [ref=e331]: 복구
        - tab "다변량 이상 탐지(Isolation Forest) api-gateway 복구" [ref=e332] [cursor=pointer]:
          - generic [ref=e345]:
            - text: 다변량 이상 탐지(Isolation Forest)
            - generic [ref=e346]: api-gateway
          - generic [ref=e347]: 복구
      - tabpanel [ref=e348]:
        - heading "디스크 고갈 예측 장애 244분 전 예측" [level=3] [ref=e349]
        - generic [ref=e350]: web-01:/var 디스크가 4시간 내 가득 찰 것으로 예측 (현재 73.5%)
        - generic [ref=e351]:
          - generic [ref=e352]: 조치 전
          - generic [ref=e354]: 조치 안 했을 때
          - generic [ref=e356]: 조치 후
        - img "디스크 고갈 예측 지표 차트" [ref=e358]:
          - generic [ref=e359]: "0.0"
          - generic [ref=e361]: "27"
          - generic [ref=e363]: "54"
          - generic [ref=e365]: "81"
          - generic [ref=e367]: "108"
          - generic [ref=e369]: 가득 참
          - generic [ref=e374]: 증상 시작
          - generic [ref=e375]:
            - text: 탐지
            - generic [ref=e376]: · 조치
            - generic [ref=e377]: · 복구
          - generic [ref=e378]: 장애 예상
          - generic [ref=e379]: 0분
          - generic [ref=e380]: 231분
          - generic [ref=e381]: 462분
        - list [ref=e382]:
          - listitem [ref=e383]:
            - generic [ref=e384]: 증상
            - text: 60분
          - listitem [ref=e388]:
            - generic [ref=e389]: 탐지·알림
            - text: DiskWillFillIn4h @168분
          - listitem [ref=e393]:
            - generic [ref=e394]: 룰 매칭
            - text: 디스크 고갈 예측 -> 정리
          - listitem [ref=e398]:
            - generic [ref=e399]: 조치
            - text: disk_cleanup.yml
          - listitem [ref=e402]:
            - generic [ref=e403]: 복구
            - text: 171분 (MTTR 3분)
        - generic [ref=e407]:
          - generic [ref=e408]:
            - generic [ref=e409]: 실행 명령 (dry-run)
            - generic [ref=e412]: "ansible-playbook playbooks/disk_cleanup.yml -e '{\"target\": \"web-01:/var\"}'"
            - generic [ref=e413]: journalctl --vacuum-size=500M && logrotate -f /etc/logrotate.conf
          - generic [ref=e414]:
            - generic [ref=e415]:
              - text: 원인 분석 초안
              - generic [ref=e419]: 규칙 기반
            - button "LLM으로 다시 분석" [ref=e420] [cursor=pointer]
            - alert [ref=e426]: LLM_API_KEY가 설정되지 않았습니다
            - generic [ref=e427]: "web-01:/var 디스크가 4시간 내 가득 찰 것으로 예측 (현재 73.5%). 가능성 높은 원인: 로그/임시 파일 누적 증가."
            - list [ref=e428]:
              - listitem [ref=e429]: logrotate 설정과 보관 기간 점검
              - listitem [ref=e432]: /var 사용량 상위 디렉터리 확인
              - listitem [ref=e435]: 디스크 증설 또는 보관 정책 조정
    - heading "복구 시간 비교 (자동 vs 수동)" [level=2] [ref=e438]
    - img "자동 복구 시간과 수동 복구 시간 비교" [ref=e443]:
      - generic [ref=e444]:
        - generic [ref=e445]: 디스크 고갈 예측
        - generic [ref=e448]: 3분
      - generic [ref=e449]:
        - generic [ref=e450]: 서비스 다운
        - generic [ref=e453]: 2분
      - generic [ref=e454]:
        - generic [ref=e455]: 링크 플랩
        - generic [ref=e458]: 2분
      - generic [ref=e459]:
        - generic [ref=e460]: 지연 증가
        - generic [ref=e463]: 3분
      - generic [ref=e464]:
        - generic [ref=e465]: OOMKilled
        - generic [ref=e468]: 3분
      - generic [ref=e469]:
        - generic [ref=e470]: CrashLoopBackOff
        - generic [ref=e473]: 3분
      - generic [ref=e474]:
        - generic [ref=e475]: SSH 무차별 대입
        - generic [ref=e478]: 2분
      - generic [ref=e479]:
        - generic [ref=e480]: 컨테이너 이상 행위(Falc…
        - generic [ref=e483]: 2분
      - generic [ref=e484]:
        - generic [ref=e485]: 다변량 이상 탐지(Isola…
        - generic [ref=e488]: 3분
      - generic [ref=e489]: 회색 = 수동 대응 가정 30분
    - heading "조치 내역" [level=2] [ref=e490]
    - table [ref=e495]:
      - rowgroup [ref=e496]:
        - row [ref=e497]:
          - columnheader "분야" [ref=e498]
          - columnheader "장애" [ref=e499]
          - columnheader "탐지" [ref=e500]
          - columnheader "playbook" [ref=e501]
          - columnheader "상태" [ref=e502]
      - rowgroup [ref=e503]:
        - row [ref=e504]:
          - cell "server" [ref=e505]
          - cell "디스크 고갈 예측" [ref=e506]
          - cell "168분" [ref=e507]
          - cell [ref=e508]:
            - code [ref=e509]: playbooks/disk_cleanup.yml
          - cell "복구" [ref=e510]
        - row [ref=e511]:
          - cell "server" [ref=e512]
          - cell "서비스 다운" [ref=e513]
          - cell "301분" [ref=e514]
          - cell [ref=e515]:
            - code [ref=e516]: playbooks/service_restart.yml
          - cell "복구" [ref=e517]
        - row [ref=e518]:
          - cell "network" [ref=e519]
          - cell "링크 플랩" [ref=e520]
          - cell "200분" [ref=e521]
          - cell [ref=e522]:
            - code [ref=e523]: playbooks/interface_reset.yml
          - cell "복구" [ref=e524]
        - row [ref=e525]:
          - cell "network" [ref=e526]
          - cell "지연 증가" [ref=e527]
          - cell "361분" [ref=e528]
          - cell [ref=e529]:
            - code [ref=e530]: playbooks/route_failover.yml
          - cell "복구" [ref=e531]
        - row [ref=e532]:
          - cell "kubernetes" [ref=e533]
          - cell "OOMKilled" [ref=e534]
          - cell "330분" [ref=e535]
          - cell [ref=e536]:
            - code [ref=e537]: playbooks/k8s_rollback.yml
          - cell "복구" [ref=e538]
        - row [ref=e539]:
          - cell "kubernetes" [ref=e540]
          - cell "CrashLoopBackOff" [ref=e541]
          - cell "341분" [ref=e542]
          - cell [ref=e543]:
            - code [ref=e544]: playbooks/k8s_rollback.yml
          - cell "복구" [ref=e545]
        - row [ref=e546]:
          - cell "security" [ref=e547]
          - cell "SSH 무차별 대입" [ref=e548]
          - cell "220분" [ref=e549]
          - cell [ref=e550]:
            - code [ref=e551]: playbooks/block_ip.yml
          - cell "복구" [ref=e552]
        - row [ref=e553]:
          - cell "security" [ref=e554]
          - cell "컨테이너 이상 행위(Falco)" [ref=e555]
          - cell "350분" [ref=e556]
          - cell [ref=e557]:
            - code [ref=e558]: playbooks/isolate_pod.yml
          - cell "복구" [ref=e559]
        - row [ref=e560]:
          - cell "ai" [ref=e561]
          - cell "다변량 이상 탐지(Isolation Forest)" [ref=e562]
          - cell "382분" [ref=e563]
          - cell [ref=e564]:
            - code [ref=e565]: playbooks/scale_out.yml
          - cell "복구" [ref=e566]
    - generic [ref=e567]: 수동 대응 30분은 비교용 가정값입니다. 모든 조치는 dry-run으로 명령만 기록합니다.
  - alert [ref=e568]
```

# Test source

```ts
  1  | import { test, expect } from "@playwright/test";
  2  | 
  3  | test("renders KPIs, flow and all domains", async ({ page }) => {
  4  |   await page.goto("/");
  5  |   await expect(page.getByRole("heading", { name: "Self-Healing Ops" })).toBeVisible();
  6  |   await expect(page.getByText("자동 복구", { exact: true }).first()).toBeVisible();
  7  |   await expect(page.getByText("9/9")).toBeVisible();
  8  |   await expect(page.getByRole("list", { name: "처리 흐름" }).getByRole("listitem")).toHaveCount(5);
  9  |   for (const d of ["네트워크", "서버", "쿠버네티스", "보안", "AI"]) await expect(page.locator(".domain", { hasText: d }).first()).toBeVisible();
  10 | });
  11 | 
  12 | test("selecting an incident updates chart, command and RCA", async ({ page }) => {
  13 |   await page.goto("/");
  14 |   await page.getByTestId("inc-security_ssh_bruteforce").click();
  15 |   const d = page.getByTestId("detail");
  16 |   await expect(d.getByRole("heading", { name: /SSH 무차별 대입/ })).toBeVisible();
  17 |   await expect(d.locator("pre").first()).toContainText("block_ip.yml");
  18 |   await expect(d.locator("pre").nth(1)).toContainText("nft add element inet filter blocklist { 45.148.10.12 timeout 1h }");
  19 |   await expect(d.getByRole("img", { name: /차트/ })).toBeVisible();
  20 |   await expect(d.getByText("규칙 기반")).toBeVisible();
  21 | });
  22 | 
  23 | test("api returns incidents without heavy series", async ({ request }) => {
  24 |   const r = await request.get("/api/incidents");
  25 |   expect(r.ok()).toBe(true);
  26 |   const j = await r.json();
  27 |   expect(j.source).toBe("static");
  28 |   expect(j.incidents).toHaveLength(9);
  29 |   expect(j.incidents[0].series).toBeUndefined();
  30 | });
  31 | 
  32 | test("mobile viewport has no horizontal overflow", async ({ page }) => {
  33 |   await page.setViewportSize({ width: 390, height: 800 });
  34 |   await page.goto("/");
  35 |   const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  36 |   expect(over).toBeLessThanOrEqual(1);
  37 | });
  38 | 
  39 | test("LLM re-analysis button shows a clear error when no key is configured", async ({ page }) => {
  40 |   await page.goto("/");
  41 |   await page.getByTestId("rca-btn").click();
> 42 |   await expect(page.getByRole("alert")).toContainText(/LLM_API_KEY|LLM 호출 실패/);
     |                                         ^ Error: expect(locator).toContainText(expected) failed
  43 | });
  44 | 
```