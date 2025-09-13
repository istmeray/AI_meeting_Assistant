# Mattermost 서버
https://team5mattermost.ap.loclx.io/

이 디렉터리에는 Docker Compose를 사용하여 독립적인 Mattermost 서버 인스턴스(Team Edition)와 PostgreSQL 데이터베이스를 실행하기 위한 설정 파일들이 포함되어 있습니다.

## 사전 준비 사항

* Docker
* Docker Compose

## 설정 및 실행 방법

1.  **환경 변수 설정:**
    * 이 디렉터리(`mattermost-server/`)에 있는 `.env` 파일을 열어 필요한 환경 변수를 설정합니다.
    * 가장 중요한 변수는 `MM_SERVICESETTINGS_SITEURL`로, Mattermost 서버에 접근할 수 있는 실제 URL로 설정해야 합니다. (예: `http://localhost:8065`, `http://<호스트_IP>:8065`, 또는 정식 도메인)
    * `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`는 Mattermost가 사용할 PostgreSQL 데이터베이스의 접속 정보입니다. `.env` 파일에 기본값이 설정되어 있으며, 필요시 수정할 수 있습니다. (특히 `POSTGRES_PASSWORD`는 더 강력한 비밀번호로 변경하는 것을 권장합니다.)

2.  **Docker Compose를 사용하여 서비스 시작:**
    `mattermost-server/` 디렉터리 내에서 다음 명령어를 실행합니다.
    ```bash
    docker-compose -f docker-compose.mattermost.yml up -d
    ```
    * `-f docker-compose.mattermost.yml`: 사용할 Docker Compose 파일명을 명시합니다.
    * `up -d`: 서비스를 백그라운드에서 생성하고 시작합니다. 로그를 보려면 `-d` 옵션을 제거합니다.
    * 처음 실행 시 이미지를 다운로드하므로 시간이 다소 소요될 수 있습니다.

3.  **Mattermost 접속 및 초기 설정:**
    * 서비스가 정상적으로 시작되면, `.env` 파일의 `MM_SERVICESETTINGS_SITEURL`에 설정한 주소(예: `http://localhost:8065`)로 웹 브라우저를 통해 접속합니다.
    * Mattermost 초기 설정 화면이 나타나면 안내에 따라 관리자 계정을 생성하고 시스템을 설정합니다.

4.  **(챗봇 연동 시) 봇 계정 생성 및 토큰 발급:**
    * Mattermost 시스템 콘솔 또는 통합 기능 메뉴에서 챗봇이 사용할 **봇 계정(Bot Account)**을 생성합니다.
    * 생성 시 발급되는 **접근 토큰(Access Token)**을 복사하여, 챗봇 애플리케이션의 `.env` 파일 (`chatbot/.env`)에 `MATTERMOST_TOKEN` 값으로 설정합니다.
    * 챗봇 애플리케이션의 `MATTERMOST_URL`도 이 Mattermost 인스턴스의 `MM_SERVICESETTINGS_SITEURL`과 동일한 값으로 설정해야 합니다.

5.  **서비스 중지:**
    ```bash
    docker-compose -f docker-compose.mattermost.yml down
    ```

6.  **데이터 완전 삭제 (주의!):**
    만약 모든 Mattermost 데이터(DB, 파일, 설정 등)를 완전히 삭제하고 싶다면, 다음 명령어를 사용합니다.
    ```bash
    docker-compose -f docker-compose.mattermost.yml down -v
    ```
    이 명령어는 Docker 볼륨까지 삭제하므로, 모든 데이터가 영구적으로 사라집니다. 신중하게 사용하십시오.

## 참고 사항
http://localhost:8065/signup_user_complete/?id=bhex18oq67r3b86yrehme1igqc

* 이 설정은 주로 로컬 개발 및 테스트 환경을 위한 것입니다. 프로덕션 환경에서는 Mattermost 공식 문서를 참고하여 보안, 백업, 확장성 등을 고려한 추가 설정이 필요합니다.
* `MM_SERVICESETTINGS_SITEURL` 설정은 매우 중요하며, 이 값이 잘못되면 Mattermost의 알림, 링크 생성 등이 올바르게 작동하지 않을 수 있습니다.
* Mattermost 버전은 `docker-compose.mattermost.yml` 파일 내의 `mattermost-app` 서비스 이미지 태그(`mattermost/mattermost-team-edition:latest` 또는 특정 버전)를 수정하여 변경할 수 있습니다.
