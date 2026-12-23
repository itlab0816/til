# JPA 락과 동시성 정리

## 문제: 갱신 분실

- 읽고 → 자바에서 고치고 → 변경 감지로 저장하는 코드가 동시에 돌면, 나중에 커밋한 쪽이 앞의 변경을 덮는다
- 재고 10에서 두 번 팔았는데 9. 예외도 로그도 없다
- 기본 격리 수준(READ COMMITTED, REPEATABLE READ 등)은 대개 이걸 막아 주지 않는다

## 낙관적 락: @Version

- 엔티티에 `@Version Long version;`
- UPDATE가 `... WHERE id = ? AND version = ?`로 나간다. 바뀐 행이 0이면 `OptimisticLockException`(스프링: `ObjectOptimisticLockingFailureException`)
- DB 락이 아니다. 읽을 때 아무도 안 기다린다
- 충돌을 **알려 줄 뿐**이다. 사용자에게 돌려주거나 재시도할지 정해야 한다
- 재시도는 **트랜잭션 바깥에서 새 트랜잭션으로**. 같은 트랜잭션 안에서 다시 하면 롤백 전용 + 1차 캐시의 낡은 값 때문에 안 된다
- 충돌이 잦은 곳(인기 상품 재고)에는 안 맞는다. 실패·재시도만 늘어난다

## 비관적 락: PESSIMISTIC_WRITE

- `@Lock(LockModeType.PESSIMISTIC_WRITE)` → 보통 `SELECT ... FOR UPDATE`
- 먼저 잡은 트랜잭션이 끝날 때까지 다른 트랜잭션은 기다린다
- 트랜잭션 안에서만 의미 있다
- 락 구간에서 외부 호출 금지. 락 쥔 시간 = 남이 기다리는 시간
- 타임아웃: `jakarta.persistence.lock.timeout` 힌트. DB마다 지원이 달라 실제로 먹는지 확인
- 락 없는 일반 SELECT는 막지 못한다(MVCC)
- 여러 행을 잠글 때는 **항상 같은 순서**(ID 순) → 데드락 예방

## 조건부 UPDATE 한 문장

```java
@Modifying
@Query("update Product p set p.stock = p.stock - :qty where p.id = :id and p.stock >= :qty")
int decrease(...);   // 0이면 재고 부족
```

- 원자적. 갱신 분실·재시도·긴 락이 없다
- 영속성 컨텍스트를 건너뛴다 → `clearAutomatically = true` 또는 다시 조회
- `@Version`을 안 올린다 → 필요하면 `version = version + 1`을 직접
- 엔티티 메서드의 검증·콜백이 안 돈다

## "한 번만"은 유니크 제약

- "조회해서 없으면 저장"은 동시에 둘 다 "없다"를 본다
- `(user_id, coupon_id)` 유니크 → 두 번째 INSERT를 DB가 거절 → `DataIntegrityViolationException`을 "이미 사용함"으로
- INSERT는 플러시 때 나간다. 그 자리에서 잡으려면 `saveAndFlush()`

## synchronized가 안 되는 이유

- 서버가 여러 대면 서로 모른다
- 한 대여도 `@Transactional` 커밋은 프록시가 메서드 **밖**에서 한다 → synchronized를 빠져나온 뒤 커밋 전 틈이 생긴다

## 고르는 기준

| 상황 | 방법 |
|---|---|
| 충돌 드묾, 실패하면 다시 하면 됨 | 낙관적 락 |
| 충돌 잦음, 순서 보장 필요 | 비관적 락 |
| 단순 증감 | 조건부 UPDATE |
| 한 번만 | 유니크 제약 |

## 블로그 글

자세한 설명: [JPA 심화 3: 낙관적 락과 비관적 락](https://dev.dduming.com/posts/jpa-locking-concurrency/)
