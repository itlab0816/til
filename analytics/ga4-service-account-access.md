# GA4에 새 서비스 계정 권한을 줄 때 "Google 계정과 일치하지 않습니다"가 뜨는 경우

## 상황

GA4 Data API로 조회수를 읽으려고 Google Cloud에서 서비스 계정을 새로 만들었다.
GA4 관리 > 속성 액세스 관리에서 그 서비스 계정 이메일을 추가하려 하자 "이메일이 Google 계정과 일치하지 않습니다"가 떴다.
잠시 기다렸다가 다시 시도해도 같았다.

## 원인

새로 만든 서비스 계정을 GA 관리 화면이 거부하는 경우가 알려져 있다. 계정 자체에는 문제가 없다.

## 해결

화면 대신 GA Admin API로 권한을 넣는다. API Explorer에서 바로 호출할 수 있다.

- 메서드: `properties.accessBindings.create` (v1alpha)
- parent: `properties/<속성 ID>`
- 요청 본문:

```json
{
  "user": "<서비스 계정 이메일>",
  "roles": ["predefinedRoles/viewer"]
}
```

200이 오면 속성 액세스 관리 화면에도 그 계정이 "뷰어"로 나타난다.

## 주의

- API Explorer 편집기에는 이미 `{ }`가 들어 있다. 위 JSON을 그대로 붙이면 중괄호가 한 겹 더 생기니 하나를 지운다.
- 읽기만 하는 용도라면 `viewer`면 충분하다. 권한을 더 주지 않는다.
