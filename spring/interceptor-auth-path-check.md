# 인터셉터 권한 체크는 requestURI 말고 lookupPath 로

## 1. requestURI 로 비교하면 우회된다

`request.getRequestURI()`는 디코딩도 정규화도 안 된 원본이다. Spring 매핑은 정리된 경로로 핸들러를 찾는다. 둘이 어긋나는 요청이 생긴다.

```java
if (request.getRequestURI().startsWith("/admin")) { /* 권한 확인 */ }
```

`/%61dmin/users`(`%61` = `a`), `//admin/users`는 이 검사를 건너뛰는데 Spring 5.3에서 `/admin/users` 핸들러로 그대로 간다. 컨텍스트 경로가 붙어도 빗나간다.

## 2. Spring 5.3: getResolvedLookupPath 로 비교한다

인터셉터 시점에는 매핑이 계산해 둔 경로(lookupPath)를 꺼낼 수 있다.

```java
String path = UrlPathHelper.getResolvedLookupPath(request);
```

Spring 5.3 기본 설정에서 확인한 결과는 다음과 같다.

| 요청 | 핸들러 | lookupPath |
|---|---|---|
| `/admin/users` | 찾음 | `/admin/users` |
| `/%61dmin/users` | 찾음 | `/admin/users` |
| `/admin;x=1/users` | 찾음 | `/admin/users` |
| `//admin/users` | 찾음 | `/admin/users` |

디코딩하고 `;` 뒤 내용을 빼고 중복 `/`를 합친 경로라, 핸들러를 찾은 경로와 같다. 그래서 문자열로 비교해도 우회되지 않는다.

## 3. Spring 6 / Boot 2.6+ 로 올리면 깨진다

기본 매칭 방식이 `AntPathMatcher`에서 `PathPatternParser`로 바뀐다. 이 방식은 lookupPath 속성을 지우기 때문에 같은 코드가 예외를 던진다.

```
IllegalArgumentException: Expected lookupPath in request attribute "org.springframework.web.util.UrlPathHelper.PATH".
```

옵션을 건드리지 않는 대체는 꺼내 오는 대신 **직접 계산**하는 것이다.

```java
String path = UrlPathHelper.defaultInstance.getLookupPathForRequest(request);
```

Spring 7.0.8에서 확인하니 `/%61dmin/users`, `/admin;x=1/users`, 컨텍스트 경로 `/app`이 붙은 요청 모두 `/admin/users`로 나왔고 deprecated도 아니다. 요청마다 다시 계산한다는 점만 다르다.

`spring.mvc.pathmatch.matching-strategy=ant_path_matcher`로 예전 방식으로 되돌리면 그대로 쓸 수 있다. 다만 Spring 7에서는 이 방식의 설정 메서드(`PathMatchConfigurer.setPathMatcher` 등)가 deprecated라 오래 버틸 방법은 아니다.

대신 쓸 수 있는 `ServletRequestPathUtils.getCachedPathValue`는 `/%61dmin/users`를 **인코딩된 그대로** 돌려준다. 문자열 비교로 바꾸면 1번처럼 다시 뚫린다. 이때는 패턴 매칭으로 비교한다. `PathPattern`은 세그먼트를 디코딩해서 비교한다.

```java
PathPattern admin = PathPatternParser.defaultInstance.parse("/admin/**");
boolean needsAdmin = admin.matches(
        ServletRequestPathUtils.getParsedRequestPath(request).pathWithinApplication());
```

가장 간단한 대체는 경로 판단을 Spring에 맡기는 것이다. 인터셉터를 등록할 때 `addPathPatterns("/admin/**")`로 걸면, 매핑과 같은 방식으로 비교해서 `/%61dmin/users`에도 인터셉터가 걸린다(6.1에서 확인).

경로 대신 `HandlerMethod`의 어노테이션으로 권한을 판단하면, 버전이나 매칭 방식과 상관없이 안전하다.

> Spring 5.3.39와 6.1에서 `MockHttpServletRequest`로 확인했다. 실제 서블릿 컨테이너는 일부 요청을 먼저 막거나 정규화하므로 결과가 다를 수 있다.
