# 공통화할 때 전략 패턴과 템플릿 메서드 고르기

## 출발점

흐름(순서)은 같고 몇몇 단계의 내용만 다를 때, 공통화 방법으로 두 패턴이 후보가 된다.
패턴을 고르기 전에 같은 것과 다른 것부터 나눈다.

- 같다: 순서, 이력 저장, 후처리
- 다르다: 요청 형식, 암호화 방식, 응답 해석

## 템플릿 메서드: 상속으로 끼운다

부모가 흐름을 `final` 메서드로 고정하고, 달라지는 단계만 자식이 구현한다.

```java
public abstract class Client {
    public final Result send(Command c) {
        String raw = http.post(endpoint(), encrypt(build(c)));
        return interpret(raw);
    }
    protected abstract String endpoint();
    protected abstract String build(Command c);
    protected abstract Result interpret(String raw);
    protected String encrypt(String body) { return body; }
}
```

- `final`이어야 자식이 흐름을 바꾸지 못한다.
- 달라지는 축이 하나일 때 가장 단순하다.

## 전략 패턴: 조합으로 끼운다

달라지는 축마다 인터페이스로 꺼내고, 흐름을 쥔 클래스 하나가 주입받는다.

```java
public interface Encryptor { String encrypt(String body); }
public interface Interpreter { Result interpret(String raw); }

public class Sender {
    public Result send(Spec spec, Command c) {
        String raw = http.post(spec.endpoint(),
                spec.encryptor().encrypt(spec.builder().build(c)));
        return spec.interpreter().interpret(raw);
    }
}
```

- 같은 구현(예: 같은 암호화 방식)을 여러 곳이 나눠 쓴다. 복사가 없다.
- 부품 하나만 따로 단위 시험할 수 있다.

## 고르는 기준

| 상황 | 쪽 |
|------|----|
| 달라지는 축이 하나, 늘 일도 없다 | 템플릿 메서드 |
| 축이 여러 개라 조합이 생긴다 | 전략 |
| 같은 재정의가 두 곳 이상에 복사된다 | 전략 |
| 일부 자식만 쓰는 빈 훅이 부모에 생긴다 | 전략 |
| 다른 부분만 따로 시험하고 싶다 | 전략 |

템플릿 메서드로 시작하고, 빈 훅이나 복사된 재정의가 보이면 전략으로 옮긴다.
축이 하나뿐인데 전략을 꺼내면 인터페이스만 늘어 오히려 읽기 어렵다.

## 덧붙여

- 판단(재시도할지, 취소할지)은 공통 흐름에 두고, 구현체는 사실(응답이 무엇인지)만 돌려준다. 그래야 판단을 한 곳에서 고친다.
- 결과는 성공·실패 둘이 아니라 성공·확실한 실패·모름 셋으로 둔다. 타임아웃 같은 "모름"을 실패로 접으면 실제로는 처리된 건을 취소하게 된다.
- 둘만 보고 만든 추상화는 세 번째에서 틀리기 쉽다. 구현이 셋쯤 모였을 때 묶는다.

## 실제 사례

업체별로 복제된 배치에 적용해 보고 보류한 과정: [블로그 글](https://itlab0816.github.io/posts/coupon-status-batch-strategy-pattern/)
