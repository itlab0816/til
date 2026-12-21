# Spring Security 기본 구조 정리

## 한 줄

인증(누구인가)과 인가(무엇을 해도 되나)를 **서블릿 필터 단계**에서 처리하는 스프링 보안 프레임워크.

## 어디서 동작하나

```
요청
 → 서블릿 필터 체인
    → DelegatingFilterProxy → FilterChainProxy → SecurityFilterChain   ← Spring Security
 → DispatcherServlet
    → 인터셉터 → 컨트롤러
```

- 인터셉터보다 **앞**, 컨트롤러에 닿기 전에 막는다.
- `SecurityFilterChain`은 여러 개 둘 수 있고, 요청마다 처음 맞는 체인 하나가 쓰인다.

## 핵심 객체

- `SecurityContextHolder` → `SecurityContext` → `Authentication`
  - `Authentication`: 누구인지(principal), 증명(credentials), 권한 목록(authorities)
- `AuthenticationManager`(보통 `ProviderManager`) → `AuthenticationProvider`들에게 인증을 맡긴다
- `UserDetailsService`: 사용자 정보 조회, `PasswordEncoder`: 비밀번호 해시 비교

## 필터 몇 개 (순서대로 일부)

- `SecurityContextHolderFilter`: 저장된 인증 정보를 꺼내 둔다
- `CsrfFilter`: CSRF 토큰 확인
- `UsernamePasswordAuthenticationFilter`: 폼 로그인 처리
- `ExceptionTranslationFilter`: 보안 예외를 응답으로 바꾼다
  - 인증 안 됨 → `AuthenticationEntryPoint` (401 또는 로그인 페이지로)
  - 권한 없음 → `AccessDeniedHandler` (403)
- `AuthorizationFilter`: 맨 끝에서 URL 규칙으로 인가

## URL 규칙

```java
@Bean
SecurityFilterChain filterChain(HttpSecurity http) throws Exception {
    http
        .authorizeHttpRequests(auth -> auth
            .requestMatchers("/public/**").permitAll()
            .requestMatchers("/admin/**").hasRole("ADMIN")
            .anyRequest().authenticated())     // 나머지는 기본으로 막는다
        .formLogin(Customizer.withDefaults());
    return http.build();
}
```

- 위에서부터 **처음 맞는 규칙 하나**만 적용된다. 넓은 규칙을 위에 두면 아래 규칙이 무시된다.
- 마지막 `anyRequest()`로 **기본값을 막기**로 둔다. 규칙을 빠뜨린 경로도 열리지 않는다.
- `hasRole("ADMIN")`은 `ROLE_ADMIN` 권한과 비교한다. `hasAuthority`는 적은 문자열 그대로.
- 예전 `WebSecurityConfigurerAdapter` 상속 방식은 6.0에서 없어졌다. `SecurityFilterChain` 빈으로 등록한다.

## 메서드 권한

```java
@EnableMethodSecurity
@Configuration
class MethodSecurityConfig {}

@PreAuthorize("hasRole('ADMIN')")
public void deleteUser(Long id) { ... }
```

경로와 상관없이 메서드에 권한이 붙는다. URL 규칙과 함께 두면 한쪽을 빠뜨려도 다른 쪽이 막는다.

## 인터셉터에서 직접 권한을 검사할 때와 비교

| | 인터셉터 경로 검사 | Spring Security |
|---|---|---|
| 위치 | DispatcherServlet 안 | 그 앞 필터 |
| 경로 비교 | 직접 짠 문자열 비교 → 우회 위험 | MVC가 있으면 MVC와 같은 방식으로 비교하는 매처 |
| 수상한 URL | 그대로 들어온다 | `StrictHttpFirewall`이 `;`, `//`, 인코딩된 `/`, `../` 등을 기본 거부 |
| 기본값 | 검사 대상을 빠뜨리면 열린다 | `anyRequest()`로 막기가 기본 |
| 실패 응답 | 직접 만든다 | 401/403 처리 구조가 있다 |
| 테스트 | 직접 | `@WithMockUser` 등 지원 |

## 조심할 점

- **CSRF**는 기본으로 켜져 있다. 세션·쿠키로 인증하면 필요하고, 헤더 토큰만 쓰는 무상태 API는 끄는 경우가 많다. 이유를 알고 끈다.
- **세션 vs 토큰**: 기본은 세션. JWT를 쓰면 `oauth2ResourceServer` 설정과 세션 미생성(`STATELESS`)을 함께 생각한다.
- `permitAll()`은 필터를 **거치되 통과**시키는 것이고, `web.ignoring()`은 필터를 **아예 건너뛴다**. 무시 목록은 정적 자원 정도로만.
- 401(누군지 모름)과 403(알지만 권한 없음)을 섞지 않는다.
