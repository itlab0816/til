# JPA 조회 성능 정리

## 먼저 SQL을 본다

- `logging.level.org.hibernate.SQL=debug`: 실행되는 SQL (`show-sql`은 표준출력이라 로그 설정을 쓴다)
- 바인딩 값: Hibernate 6은 `org.hibernate.orm.jdbc.bind=trace`, 5는 `org.hibernate.type.descriptor.sql=trace`
- `hibernate.generate_statistics=true`: 쿼리 수 등 통계
- 테스트에서 **쿼리 수를 세서** 검증하면 N+1이 다시 생기는 걸 막는다

## 연관 가져오기: 기본 규칙

- 연관은 전부 `LAZY`. 필요한 곳에서만 함께 가져온다
- `ToOne`(회원 → 팀): **페치 조인**. 행이 늘지 않아 페이징도 된다
- `ToMany`(팀 → 회원들): **배치 크기**. 페치 조인은 한계가 많다
- 화면·API용으로 일부 컬럼만 필요: **DTO 조회**

## 페치 조인의 한계

- **컬렉션 + 페이징**: 조인으로 행이 늘어 DB에서 못 자른다 → Hibernate가 경고 후 **전부 메모리에 올려** 자른다
- **컬렉션 둘 이상**: `List` 둘을 같이 페치 조인하면 `MultipleBagFetchException`. `Set`이면 되지만 행이 곱으로 늘어난다
- **페치 조인 대상에 조건 걸지 않기**: 걸러진 컬렉션이 영속성 컨텍스트에 "전부"인 것처럼 남는다
- **중복 행**: 컬렉션 페치 조인은 부모가 자식 수만큼 반복. Hibernate 5는 `distinct` 필요, 6은 자동으로 걸러 준다

## 배치 크기

- `spring.jpa.properties.hibernate.default_batch_fetch_size=100` 또는 `@BatchSize`
- 지연 로딩을 하나씩 대신 `IN (...)`으로 묶는다. 쿼리 수 = 1 + ⌈N ÷ 배치 크기⌉
- 컬렉션에도 적용되고 페이징과 함께 써도 된다

## DTO 조회

```java
select new com.example.MemberRow(m.id, m.name, t.name)
from Member m join m.team t
```

- 필요한 컬럼만, 영속성 컨텍스트에 안 올라간다(변경 감지·스냅샷 없음)
- DTO 조회에는 **페치 조인을 못 쓴다**(일반 조인으로)
- 수정할 데이터는 엔티티로, 보여 주기만 할 데이터는 DTO로

## 읽기 전용

- `@Transactional(readOnly = true)`: 플러시를 하지 않고, 스냅샷을 보관하지 않아 메모리·비교 비용이 준다
- 조회 서비스 기본값으로 두고, 쓰는 메서드만 `@Transactional`

## 페이징과 대량 조회

- `Page`는 count 쿼리를 따로 낸다. 조인이 무거우면 `countQuery`를 따로 쓰거나, 전체 개수가 필요 없으면 `Slice`
- 대량 조회는 1차 캐시에 다 쌓인다 → 묶음마다 `flush()`·`clear()`, 또는 그 부분은 SQL로

## 블로그 글

자세한 설명: [JPA 조회 성능](https://dev.dduming.com/posts/jpa-query-performance/)
