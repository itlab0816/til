# JPA 대량 처리 정리

## 반복문 save의 문제

- 영속성 컨텍스트에 엔티티·스냅샷이 계속 쌓인다 → 갈수록 느려지고 메모리 부족
- INSERT가 한 건씩 나간다
- 트랜잭션 하나 → 중간 실패 시 전부 롤백

## 저장

- N건마다 `em.flush()` + `em.clear()`. clear 뒤 엔티티는 준영속
- JDBC 배치:

```yaml
spring.jpa.properties.hibernate:
  jdbc.batch_size: 500
  order_inserts: true
  order_updates: true
```

- **`IDENTITY`는 INSERT 배치가 안 된다** (persist 때 ID가 필요해서 바로 INSERT)
- `SEQUENCE` + `allocationSize`면 배치 가능
- 시퀀스 없는 DB + 자동 증가면 대량 구간은 `JdbcTemplate.batchUpdate`
- MySQL Connector/J: `rewriteBatchedStatements=true` 없으면 배치여도 한 문장씩
- ID를 직접 채운 엔티티를 `save()` → `merge` → SELECT 먼저. `Persistable.isNew()`로 바로잡기

## 트랜잭션 나누기

- 청크마다 트랜잭션, 진행 위치(마지막 ID) 기록 → 실패한 청크부터 재시작
- 전부-아니면-전무가 깨지므로 중간 상태 허용 여부·멱등성을 같이 설계
- 정기 작업이면 스프링 배치

## 벌크 UPDATE/DELETE

- `@Modifying(clearAutomatically = true, flushAutomatically = true)` + JPQL update/delete
- 영속성 컨텍스트, cascade, orphanRemoval, 콜백, `@Version` 전부 건너뜀
- 부모 벌크 삭제는 자식을 안 지운다 → 자식부터
- 너무 크면 락·복제 지연 → ID 범위로 나눠 실행

## 읽기

- OFFSET 페이징: 뒤로 갈수록 느리고, 처리 중 데이터가 바뀌면 건너뛰거나 중복
- 키셋 페이징: `where id > :lastId order by id` + limit. 정렬 키는 유일하게
- 내보내기만 하면 DTO 조회 (1차 캐시 메모리 없음)
- `Stream<T>` 반환: 트랜잭션 필요, 다 쓰면 close, 엔티티면 주기적 clear. fetch size 설정은 DB마다 다름
- `StatelessSession`: 1차 캐시·변경 감지·cascade 없음. 고친 건 `update()`로 직접
- IN 절은 나눠서 (Oracle은 1000개 제한)

## 고르는 기준

| 작업 | 방법 |
|---|---|
| 수천 건, 로직 필요 | JPA + flush/clear + 배치 |
| 대량 단순 INSERT, 자동 증가 ID | JdbcTemplate |
| 조건 하나로 일괄 수정 | 벌크 쿼리 |
| 끝까지 읽기 | 키셋 + DTO |
| 재시작 필요 | 청크 트랜잭션 |

## 블로그 글

자세한 설명: [JPA 심화 5: 대량 처리](https://dev.dduming.com/posts/jpa-bulk-processing/)
