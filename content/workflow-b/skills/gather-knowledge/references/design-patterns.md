# Design Patterns

A learning reference to the 23 classic "Gang of Four" design patterns, grouped
into the three categories used by the refactoring.guru catalog. Each pattern
follows the same structure so you can study and compare them consistently.

## What is a design pattern?

A design pattern is a typical, reusable solution to a commonly occurring
problem in software design. It is not a finished piece of code you paste into
your program — it is a general concept, a customizable blueprint that you adapt
to the particulars of your own situation. Two programs that apply the same
pattern can end up with quite different code.

Patterns are often confused with algorithms, but they operate at different
levels. An algorithm defines a clear, fixed set of steps that achieve a goal —
like a cooking recipe. A pattern is a higher-level description of a solution —
more like a blueprint: you can see the result and its features, but the exact
order of implementation is up to you.

Most pattern descriptions are written to a common template so they can be
studied and compared. The usual parts are:

- **Intent** — a brief statement of the problem and the solution.
- **Motivation** — a fuller explanation of the problem and how the pattern
  solves it.
- **Structure** — the classes that make up the pattern and how they relate.
- **Code example** — an implementation in a popular language.

Some descriptions add applicability, implementation steps, and relations to
other patterns. Knowing patterns gives you a toolkit of proven solutions to
common problems, and a shared vocabulary: you can say "use a Factory here" and
your teammates immediately understand the idea.

## The three categories

The catalog divides the classic patterns into three groups by the kind of
problem they address:

- **Creational patterns** provide various object creation mechanisms that
  increase flexibility and reuse of existing code. They concern *how* objects
  are made. (Factory Method, Abstract Factory, Builder, Prototype, Singleton)

- **Structural patterns** explain how to assemble objects and classes into
  larger structures while keeping those structures flexible and efficient. They
  concern *how* objects are composed. (Adapter, Bridge, Composite, Decorator,
  Facade, Flyweight, Proxy)

- **Behavioral patterns** are concerned with algorithms and the assignment of
  responsibilities between objects. They concern *how* objects communicate.
  (Chain of Responsibility, Command, Interpreter, Iterator, Mediator, Memento,
  Observer, State, Strategy, Template Method, Visitor)

---

# Creational patterns

Creational patterns give you flexible, decoupled ways to create objects, so
your code does not depend on the concrete classes it instantiates.

## Factory Method

**Intent** — Factory Method is a creational pattern that provides an interface
for creating objects in a superclass, while letting subclasses alter the type
of objects that will be created. Also known as Virtual Constructor.

**Problem** — Imagine a logistics app whose first version only handles trucks,
so most of the code lives inside a `Truck` class. When sea transport is added,
the code is so tightly coupled to `Truck` that adding a `Ship` means changes
scattered throughout the program and conditionals selecting the transport type.
Each new transport type makes it worse.

**Solution** — Replace direct `new` calls with calls to a special *factory
method*. Objects are still created with `new`, but now inside the factory
method, and subclasses can override that method to change the class of the
product returned. All products must share a common interface or base class, so
the code that uses the factory method treats every product the same way and
does not care which concrete type came back.

**Structure**

- **Product** — the interface common to all objects the creator and its
  subclasses can produce.
- **Concrete Products** — the different implementations of the product
  interface.
- **Creator** — declares the factory method returning products; creating
  products is not its main responsibility, and it usually has core business
  logic that relies on them. It may supply a default product implementation.
- **Concrete Creators** — override the factory method to return a different
  concrete product.

```mermaid
classDiagram
    class Creator {
        +factoryMethod() Product
        +someOperation()
    }
    class ConcreteCreator {
        +factoryMethod() Product
    }
    class Product {
        <<interface>>
    }
    class ConcreteProduct
    Creator <|-- ConcreteCreator
    Product <|.. ConcreteProduct
    Creator ..> Product : creates
    ConcreteCreator ..> ConcreteProduct : creates
```

**When to use**

- When you do not know beforehand the exact types and dependencies of the
  objects your code should work with.
- When you want to let users of a library or framework extend its internal
  components through inheritance.
- When you want to save system resources by reusing existing objects instead
  of rebuilding them each time.

**Trade-offs**

- *Pros:* avoids tight coupling between the creator and the concrete products;
  centralizes product-creation code (Single Responsibility Principle); lets you
  introduce new product types without breaking existing client code
  (Open/Closed Principle).
- *Cons:* the code can become more complicated because you must introduce many
  new subclasses to implement the pattern.

**Source** — https://refactoring.guru/design-patterns/factory-method

## Abstract Factory

**Intent** — Abstract Factory is a creational pattern that lets you produce
families of related objects without specifying their concrete classes.

**Problem** — Suppose you build furniture products in several styles — Modern,
Victorian, Art Deco — each with matching pieces (chair, sofa, coffee table).
You need to create individual pieces that match the family they belong to, and
you do not want to change existing code every time a new family or product is
added. Coupling client code to concrete furniture classes makes both goals hard.

**Solution** — Declare an abstract interface for each distinct product (chair,
sofa, table). Then declare an *abstract factory* — an interface with a creation
method for every product in the family. Each variant gets a *concrete factory*
that produces the matching set of products. Client code works only through the
abstract product and factory interfaces, so it stays independent of concrete
classes. The concrete factory is chosen once, at initialization, based on
configuration or the environment.

**Structure**

- **Abstract Products** — interfaces for each distinct product in a family.
- **Concrete Products** — variant-specific implementations, grouped by family.
- **Abstract Factory** — interface declaring creation methods for each abstract
  product.
- **Concrete Factories** — implement the creation methods, each producing one
  variant's set of products.
- **Client** — uses only the abstract factory and abstract product interfaces.

```mermaid
classDiagram
    class AbstractFactory {
        <<interface>>
        +createChair() Chair
        +createSofa() Sofa
    }
    class ModernFactory {
        +createChair() Chair
        +createSofa() Sofa
    }
    class VictorianFactory {
        +createChair() Chair
        +createSofa() Sofa
    }
    class Chair { <<interface>> }
    class Sofa { <<interface>> }
    AbstractFactory <|.. ModernFactory
    AbstractFactory <|.. VictorianFactory
    ModernFactory ..> Chair : creates
    VictorianFactory ..> Chair : creates
```

**When to use**

- When your code must work with several families of related products but you
  do not want it to depend on their concrete classes.
- When products may be unknown beforehand or you want to allow future
  extensibility of the families.
- When a class has multiple factory methods that blur its main responsibility —
  extracting them into a dedicated factory clarifies things.

**Trade-offs**

- *Pros:* guarantees that the products from one factory are compatible with each
  other; avoids tight coupling between concrete products and client code;
  consolidates product creation in one place (Single Responsibility); lets you
  add new product variants without breaking existing code (Open/Closed).
- *Cons:* introduces considerable complexity through many new interfaces and
  classes.

**Source** — https://refactoring.guru/design-patterns/abstract-factory

## Builder

**Intent** — Builder is a creational pattern that lets you construct complex
objects step by step, producing different types and representations of an
object using the same construction code.

**Problem** — Complex objects need laborious, step-by-step initialization
buried inside a huge constructor with many parameters, or scattered across
client code. Trying to cover every configuration by subclassing leads to a huge
class hierarchy; folding everything into one constructor makes call sites ugly,
because most parameters go unused in any given call.

**Solution** — Extract the object construction code out of its own class and
move it into separate *builder* objects. Construction is organized into a set of
discrete steps (`buildWalls`, `buildDoor`, and so on); you call only the steps
you need for a given configuration. Different concrete builders can implement
the same steps differently, producing different representations. An optional
*Director* class defines the order in which to call the steps for a particular
configuration, hiding construction details and enabling reuse.

**Structure**

- **Builder** — interface declaring the common construction steps.
- **Concrete Builders** — provide different implementations of the steps and may
  produce products that do not share a common interface.
- **Products** — the resulting objects, possibly of different classes.
- **Director** — defines the order in which to call construction steps to build
  particular configurations.
- **Client** — associates a builder with a director and retrieves the result
  (often from the builder, since builders may produce unrelated products).

```mermaid
classDiagram
    class Director {
        -builder: Builder
        +construct()
    }
    class Builder {
        <<interface>>
        +buildStepA()
        +buildStepB()
        +getResult()
    }
    class ConcreteBuilder {
        +buildStepA()
        +buildStepB()
        +getResult() Product
    }
    Director o--> Builder
    Builder <|.. ConcreteBuilder
    ConcreteBuilder ..> Product : builds
```

**When to use**

- To get rid of a "telescoping constructor" with many optional parameters.
- When you want to create different representations of a product using similar
  construction steps.
- To construct Composite trees or other complex, nested objects step by step.
- When you want to prevent client code from accessing a product that is only
  partially constructed.

**Trade-offs**

- *Pros:* build objects step by step, defer steps, or run them recursively;
  reuse the same construction code for different representations; isolate complex
  construction code from business logic (Single Responsibility).
- *Cons:* overall complexity increases because the pattern requires several new
  classes.

**Source** — https://refactoring.guru/design-patterns/builder

## Prototype

**Intent** — Prototype is a creational pattern that lets you copy existing
objects without making your code dependent on their classes.

**Problem** — Copying an object "from the outside" is hard: some fields are
private and not visible; you must know the object's concrete class, which
couples your code to it; and sometimes you only know the interface the object
follows, not its concrete class, so you cannot reliably reproduce it.

**Solution** — Delegate the cloning to the objects themselves. Declare a common
interface — typically a single `clone` method — that every object supporting
cloning implements. The implementation creates a new object of the current
class and copies all field values into it, including private fields, since an
object can access the private members of other objects of the same class. An
optional *prototype registry* stores commonly used prototypes ready to be
cloned by name.

**Structure**

- **Prototype** — interface declaring the cloning method (usually just `clone`).
- **Concrete Prototype** — implements cloning; besides copying field values, it
  handles edge cases such as cloning linked objects and untangling recursive
  dependencies.
- **Client** — produces a copy of any object that follows the prototype
  interface.
- **Prototype Registry** *(optional)* — provides easy access to frequently used
  prototypes, storing pre-built objects ready to be copied.

```mermaid
classDiagram
    class Prototype {
        <<interface>>
        +clone() Prototype
    }
    class ConcretePrototype {
        -field
        +clone() Prototype
    }
    class Client
    Prototype <|.. ConcretePrototype
    Client ..> Prototype : clones
```

**When to use**

- When your code should not depend on the concrete classes of objects you need
  to copy — common when working with objects from third-party code via
  interfaces.
- When you want to reduce the number of subclasses that differ only in the way
  they initialize their objects; pre-configured prototype instances can stand
  in for those subclasses.

**Trade-offs**

- *Pros:* clone objects without coupling to their concrete classes; get rid of
  repeated initialization code by cloning pre-built prototypes; produce complex
  objects more conveniently; an alternative to inheritance for handling
  configuration presets.
- *Cons:* cloning complex objects that have circular references is tricky.

**Source** — https://refactoring.guru/design-patterns/prototype

## Singleton

**Intent** — Singleton is a creational pattern that ensures a class has only one
instance, while providing a global access point to that instance.

**Problem** — Singleton solves two problems at once (which is why it violates
the Single Responsibility Principle). First, it ensures a class has just one
instance — useful for controlling access to a shared resource such as a database
or a file. A regular constructor cannot do this because it always returns a new
object. Second, it provides a global access point to that instance that, unlike
an ordinary global variable, cannot be overwritten by other code.

**Solution** — Two steps make a class a singleton. Make the default constructor
private so external code cannot use `new`. Then create a static creation method
that acts as the constructor: on the first call it invokes the private
constructor, caches the object in a static field, and on every later call it
returns that cached object.

**Structure**

- **Singleton** — declares a static method (commonly `getInstance`) that returns
  the same cached instance. The constructor is hidden from client code, so
  `getInstance` is the only way to obtain the object.

```mermaid
classDiagram
    class Singleton {
        -static instance: Singleton
        -Singleton()
        +static getInstance() Singleton
    }
    Singleton ..> Singleton : returns cached instance
```

**When to use**

- When a class should have just a single instance available to all clients — for
  example, one database object shared across the program.
- When you need stricter control over global variables, guaranteeing only one
  instance exists and nothing but the class itself can replace it.

**Trade-offs**

- *Pros:* guarantees a single instance; provides a global access point to it;
  the object is initialized only when first requested (lazy initialization).
- *Cons:* violates the Single Responsibility Principle (solves two problems at
  once); can mask bad design when components know too much about each other;
  requires special handling in multithreaded code to avoid creating several
  instances; complicates unit testing, since the private constructor and static
  method are hard to mock.

**Source** — https://refactoring.guru/design-patterns/singleton

---

# Structural patterns

Structural patterns show how to assemble objects and classes into larger,
flexible structures.

## Adapter

**Intent** — Adapter is a structural pattern that allows objects with
incompatible interfaces to collaborate, by converting the interface of one
object into another that a client expects.

**Problem** — Imagine a stock-market monitoring app that downloads data in XML
and displays charts. You want to add a third-party analytics library, but it
only works with JSON. You cannot use it directly, and you may be unable to
change the library's source — or doing so could break other code that relies on
it.

**Solution** — Create an *adapter* — a special object that converts the
interface of one object so another can understand it. The adapter wraps one of
the objects, hiding the complexity of conversion. It implements the interface
the client expects and translates the client's calls into calls the wrapped
service understands (and translates results back). A *class adapter* instead
uses multiple inheritance to inherit interfaces from both objects at once,
available only in languages that support multiple inheritance.

**Structure** *(object adapter)*

- **Client** — the class containing existing business logic.
- **Client Interface** — the protocol other classes must follow to work with the
  client code.
- **Service** — a useful but incompatible class (often third-party or legacy).
- **Adapter** — implements the client interface and wraps the service,
  translating calls from the client into calls the service understands.

```mermaid
classDiagram
    class Client
    class ClientInterface {
        <<interface>>
        +method(data)
    }
    class Adapter {
        -service: Service
        +method(data)
    }
    class Service {
        +serviceMethod(specialData)
    }
    ClientInterface <|.. Adapter
    Client --> ClientInterface
    Adapter --> Service : delegates & translates
```

**When to use**

- When you want to use an existing class but its interface is not compatible
  with the rest of your code.
- When you want to reuse several existing subclasses that lack some common
  functionality that cannot be added to the superclass — an adapter can wrap
  them and add the missing behavior.

**Trade-offs**

- *Pros:* separates the interface- or data-conversion code from the primary
  business logic (Single Responsibility); lets you introduce new adapters
  without breaking existing client code (Open/Closed).
- *Cons:* overall code complexity grows with new interfaces and classes;
  sometimes it is simpler just to change the service class to match the rest of
  your code.

**Source** — https://refactoring.guru/design-patterns/adapter

## Bridge

**Intent** — Bridge is a structural pattern that lets you split a large class,
or a set of closely related classes, into two separate hierarchies —
*abstraction* and *implementation* — that can be developed independently of each
other.

**Problem** — Suppose you have a `Shape` class extended into `Circle` and
`Square`, and you want to add colors. Combining two independent dimensions
(shape and color) through inheritance produces a combinatorial explosion:
`RedCircle`, `BlueSquare`, and so on. Adding a new shape or color multiplies the
number of subclasses.

**Solution** — Switch from inheritance to composition. Extract one of the
dimensions into a separate class hierarchy, so the original class references an
object of the new hierarchy rather than holding all state and behavior itself.
`Shape` gets a reference to a `Color` object and delegates color-related work to
it. That reference is the "bridge" between the two hierarchies, which can now
grow independently.

**Structure**

- **Abstraction** — high-level control layer that delegates work to the
  implementation object.
- **Implementation** — the interface common to all concrete implementations,
  usually more primitive than the abstraction.
- **Concrete Implementations** — platform-specific code implementing that
  interface.
- **Refined Abstractions** — variants of the high-level control logic that rely
  on the implementation interface.
- **Client** — links an abstraction object with one of the implementations.

```mermaid
classDiagram
    class Abstraction {
        -impl: Implementation
        +operation()
    }
    class RefinedAbstraction
    class Implementation {
        <<interface>>
        +operationImpl()
    }
    class ConcreteImplementationA
    class ConcreteImplementationB
    Abstraction <|-- RefinedAbstraction
    Abstraction o--> Implementation
    Implementation <|.. ConcreteImplementationA
    Implementation <|.. ConcreteImplementationB
```

**When to use**

- When you want to divide and organize a monolithic class that has several
  variants of some functionality.
- When you need to extend a class across several orthogonal (independent)
  dimensions.
- When you need to switch implementations at runtime.

**Trade-offs**

- *Pros:* create platform-independent classes and apps; client code works with
  high-level abstractions and is not exposed to platform details; supports
  Open/Closed and Single Responsibility Principles.
- *Cons:* may make the code more complicated when applied to a highly cohesive
  class.

**Source** — https://refactoring.guru/design-patterns/bridge

## Composite

**Intent** — Composite is a structural pattern that lets you compose objects
into tree structures and then work with those structures as if they were
individual objects.

**Problem** — Some applications have a core model shaped like a tree — for
example, `Products` and `Boxes`, where a box can contain products or smaller
boxes, nested arbitrarily deep. Computing a total price means opening every box,
tallying its contents, and recursing into nested boxes — awkward if you must
know each object's concrete class and nesting depth in advance.

**Solution** — Work with `Products` and `Boxes` through a common interface that
declares a method for calculating the total price. For a product, it simply
returns the product's price. For a box, it iterates over its contents, asks each
item for its price (which may itself trigger recursion), and sums the results.
The client can treat every element uniformly without caring whether it is simple
or complex.

**Structure**

- **Component** — the interface describing operations common to both simple and
  complex elements of the tree.
- **Leaf** — a basic element with no sub-elements; does the actual work.
- **Container (Composite)** — an element that has sub-elements (leaves or other
  containers); delegates work to its children and aggregates results.
- **Client** — works with all elements through the component interface.

```mermaid
classDiagram
    class Component {
        <<interface>>
        +execute()
    }
    class Leaf {
        +execute()
    }
    class Composite {
        -children: Component[]
        +add(c: Component)
        +execute()
    }
    Component <|.. Leaf
    Component <|.. Composite
    Composite o--> Component : children
```

**When to use**

- When you have to implement a tree-like object structure with nested,
  recursive components.
- When you want client code to treat both simple and complex elements uniformly
  through a common interface, without distinguishing between them.

**Trade-offs**

- *Pros:* work with complex tree structures conveniently using polymorphism and
  recursion; introduce new element types without breaking existing code
  (Open/Closed).
- *Cons:* it can be hard to provide a common interface for classes whose
  functionality differs greatly; you may have to overgeneralize the component
  interface, making it harder to understand.

**Source** — https://refactoring.guru/design-patterns/composite

## Decorator

**Intent** — Decorator is a structural pattern that lets you attach new
behaviors to objects by placing them inside special wrapper objects that contain
those behaviors. Also known as Wrapper.

**Problem** — A notification library starts with a `Notifier` class that sends
email. Users then want SMS, Facebook, and Slack notifications — and combinations
of several channels at once. Creating a subclass for every combination
(`SMSAndFacebook`, `EmailAndSlackAndSMS`, ...) causes a combinatorial explosion
of classes.

**Solution** — Use aggregation/composition instead of inheritance. A *wrapper*
implements the same interface as the object it wraps and holds a reference to
it. It delegates all requests to the wrapped object but can do extra work before
or after delegating. Because the wrapper follows the same interface, clients
cannot tell wrapped from unwrapped objects, and wrappers can be stacked, each
layer adding behavior.

**Structure**

- **Component** — the common interface for both wrappers and wrapped objects.
- **Concrete Component** — the class of objects being wrapped; defines the basic
  behavior.
- **Base Decorator** — holds a reference to a wrapped object (typed as the
  component interface) and delegates all operations to it.
- **Concrete Decorators** — override methods to run extra behavior before or
  after calling the wrapped object.
- **Client** — wraps components in multiple layers of decorators.

```mermaid
classDiagram
    class Component {
        <<interface>>
        +execute()
    }
    class ConcreteComponent {
        +execute()
    }
    class BaseDecorator {
        -wrappee: Component
        +execute()
    }
    class ConcreteDecorator {
        +execute()
    }
    Component <|.. ConcreteComponent
    Component <|.. BaseDecorator
    BaseDecorator o--> Component : wrappee
    BaseDecorator <|-- ConcreteDecorator
```

**When to use**

- When you need to assign extra behaviors to objects at runtime without breaking
  the code that uses them.
- When extending an object's behavior with inheritance is awkward or impossible
  — for example, when the class is final.

**Trade-offs**

- *Pros:* extend behavior without creating new subclasses; add or remove
  responsibilities at runtime; combine several behaviors by stacking wrappers;
  divide a monolithic class into smaller classes (Single Responsibility).
- *Cons:* hard to remove a specific wrapper from the middle of a stack; hard to
  make behavior independent of the order of decorators; the initial layered
  configuration code can look ugly.

**Source** — https://refactoring.guru/design-patterns/decorator

## Facade

**Intent** — Facade is a structural pattern that provides a simplified interface
to a library, a framework, or any other complex set of classes.

**Problem** — Making code work with a broad set of objects from a sophisticated
library or framework means initializing many objects, keeping track of
dependencies, and calling methods in the right order. As a result, your business
logic becomes tightly coupled to implementation details of third-party classes,
and is hard to understand and maintain.

**Solution** — A facade is a class that provides a simple interface to a complex
subsystem containing many moving parts. It offers limited functionality compared
to using the subsystem directly, but includes just the features clients actually
care about, shielding them from the subsystem's complexity.

**Structure**

- **Facade** — provides convenient access to a particular part of the
  subsystem's functionality and routes client requests to the right components.
- **Additional Facade** — an optional extra facade to keep a single facade from
  becoming a tangle of unrelated features; can be used by clients and other
  facades.
- **Complex Subsystem** — dozens of objects that do real work; they know nothing
  about the facade.
- **Client** — uses the facade instead of calling subsystem objects directly.

```mermaid
classDiagram
    class Client
    class Facade {
        +operation()
    }
    class SubsystemA
    class SubsystemB
    class SubsystemC
    Client --> Facade
    Facade --> SubsystemA
    Facade --> SubsystemB
    Facade --> SubsystemC
```

**When to use**

- When you need a limited but straightforward interface to a complex subsystem.
- When a subsystem grows more complex and you want to reduce the configuration
  effort clients must make; a facade offers a default, "good-enough" view of the
  subsystem while advanced clients can still go deeper.
- When you want to structure a subsystem into layers, giving each layer a facade
  as its entry point and reducing coupling between layers.

**Trade-offs**

- *Pros:* isolates your code from the complexity of a subsystem.
- *Cons:* a facade can become a "god object" coupled to all classes of an app.

**Source** — https://refactoring.guru/design-patterns/facade

## Flyweight

**Intent** — Flyweight is a structural pattern that lets you fit more objects
into the available amount of RAM by sharing the common parts of state between
multiple objects, instead of keeping all the data in each object. Also known as
Cache.

**Problem** — A game spawns huge numbers of particles — bullets, missiles,
shrapnel. Each particle is a separate object storing coordinates, a vector,
speed, plus color and a sprite. On lower-end machines the game runs out of RAM
because the color and sprite — identical across many particles — are duplicated
in each object.

**Solution** — Split an object's state into two parts. *Intrinsic* state is the
constant data that is duplicated across many objects (color, sprite) and can be
shared. *Extrinsic* state is the unique, context-dependent data (coordinates,
velocity) that varies per object. A *flyweight* stores only the intrinsic state
and is immutable so it can be safely reused. The extrinsic state is moved out
into container/context objects that pass it into flyweight methods. A factory
manages a pool of flyweights and reuses existing ones. So a thousand small
context objects can each reference one shared heavy flyweight.

**Structure**

- **Flyweight** — contains the shared intrinsic state and is immutable.
- **Context** — holds the extrinsic state and a reference to a flyweight.
- **Flyweight Factory** — manages a pool of flyweights, returning an existing
  one that matches or creating a new one.
- **Client** — computes or stores the extrinsic state and works with contexts.

```mermaid
classDiagram
    class FlyweightFactory {
        -cache: Flyweight[]
        +getFlyweight(intrinsicState) Flyweight
    }
    class Flyweight {
        -intrinsicState
        +operation(extrinsicState)
    }
    class Context {
        -extrinsicState
        -flyweight: Flyweight
    }
    FlyweightFactory o--> Flyweight : pools
    Context --> Flyweight : references
```

**When to use**

- Use the Flyweight pattern only when your program must support a huge number of
  similar objects that barely fit into available RAM, and only if those objects
  contain duplicate state that can be extracted and shared between them.

**Trade-offs**

- *Pros:* can save a lot of RAM when a program has many similar objects.
- *Cons:* trades RAM for CPU cycles when some context data must be recalculated
  each time a flyweight method is called; the code becomes much more complicated,
  and new team members may wonder why state is separated the way it is.

**Source** — https://refactoring.guru/design-patterns/flyweight

## Proxy

**Intent** — Proxy is a structural pattern that lets you provide a substitute or
placeholder for another object. A proxy controls access to the original object,
allowing you to perform something either before or after the request gets
through to the original.

**Problem** — You have a massive object that consumes a lot of system resources.
You need it only occasionally, not all the time. You could create it lazily, but
that means duplicating the lazy-initialization code in every client, and it may
be impossible if the object's class comes from a closed third-party library you
cannot modify.

**Solution** — Create a new proxy class with the same interface as the original
service object. Pass the proxy to clients in place of the real object. When the
proxy receives a request, it can create the real service object, control access
to it, and do extra work — caching, logging, access checks — before or after
delegating to it. Because the proxy shares the service's interface, clients
cannot tell the difference.

**Structure**

- **Service Interface** — the interface both the service and the proxy follow.
- **Service** — the class that provides the real business logic.
- **Proxy** — holds a reference to the service, manages its lifecycle, and does
  pre/post-processing before delegating requests to it.
- **Client** — works with both service and proxy through the same interface, so
  a proxy is transparently substitutable.

```mermaid
classDiagram
    class ServiceInterface {
        <<interface>>
        +operation()
    }
    class Service {
        +operation()
    }
    class Proxy {
        -realService: Service
        +operation()
    }
    class Client
    ServiceInterface <|.. Service
    ServiceInterface <|.. Proxy
    Proxy --> Service : controls access
    Client --> ServiceInterface
```

**When to use** — the pattern's variants map to common use cases:

- **Virtual proxy (lazy initialization)** — defer creating a heavyweight object
  until it is actually needed.
- **Protection proxy (access control)** — allow only certain clients to use the
  service based on their credentials.
- **Remote proxy (remote service)** — represent a service located on a remote
  server, handling the network details transparently.
- **Logging proxy** — keep a history of requests to the service.
- **Caching proxy** — cache the results of recurring requests and manage the
  cache's lifecycle.
- **Smart reference** — track clients that hold a heavyweight object and free it
  when there are no more clients.

**Trade-offs**

- *Pros:* control the service object without clients knowing; manage the
  service's lifecycle when clients do not care; the proxy can work even if the
  service is not ready or unavailable; introduce new proxies without changing the
  service or clients (Open/Closed).
- *Cons:* the code becomes more complicated with many new classes; the response
  from the service may be delayed.

**Source** — https://refactoring.guru/design-patterns/proxy

---

# Behavioral patterns

Behavioral patterns handle algorithms and the assignment of responsibilities
between objects, focusing on communication.

## Chain of Responsibility

**Intent** — Chain of Responsibility is a behavioral pattern that lets you pass
requests along a chain of handlers. On receiving a request, each handler decides
either to process it or to pass it to the next handler in the chain.

**Problem** — An online ordering system must run a series of checks before
processing an order: authenticate the user, validate and sanitize the data,
guard against brute-force attacks, cache repeated requests, and more. Coding
these checks one after another makes the code bloated, and reusing some checks
elsewhere leads to duplication.

**Solution** — Turn each check into a standalone *handler* object with a single
method. The request and its data are passed as arguments. Link handlers into a
chain: each handler has a reference to the next one, and after processing (or
deciding not to) it either passes the request along or stops it. Handlers share
a common interface, so you can compose and reorder chains at runtime.

**Structure**

- **Handler** — the interface common to all concrete handlers, usually a single
  method for handling requests.
- **Base Handler** *(optional)* — holds the reference to the next handler and
  common boilerplate.
- **Concrete Handlers** — contain the actual processing code and decide whether
  to handle the request and whether to pass it on.
- **Client** — composes chains once or dynamically, and may send requests to any
  handler in the chain.

```mermaid
classDiagram
    class Handler {
        <<interface>>
        +setNext(h: Handler)
        +handle(request)
    }
    class BaseHandler {
        -next: Handler
        +handle(request)
    }
    class ConcreteHandlerA
    class ConcreteHandlerB
    Handler <|.. BaseHandler
    BaseHandler <|-- ConcreteHandlerA
    BaseHandler <|-- ConcreteHandlerB
    BaseHandler o--> Handler : next
```

**When to use**

- When your program must process different kinds of requests in various ways,
  but the exact types and sequences are unknown beforehand.
- When several handlers must execute in a particular order.
- When the set of handlers and their order are supposed to change at runtime.

**Trade-offs**

- *Pros:* control the order of request handling; decouple classes that invoke
  operations from those that perform them (Single Responsibility); add new
  handlers without breaking existing client code (Open/Closed).
- *Cons:* some requests may end up unhandled if they fall off the end of the
  chain.

**Source** — https://refactoring.guru/design-patterns/chain-of-responsibility

## Command

**Intent** — Command is a behavioral pattern that turns a request into a
stand-alone object containing all information about the request. This lets you
parameterize methods with different requests, delay or queue a request's
execution, and support undoable operations. Also known as Action or Transaction.

**Problem** — Building a text editor's toolbar, you create a `Button` class and
start subclassing it for every operation — copy, cut, paste, undo. This spawns a
huge number of subclasses, couples the GUI tightly to business logic, and forces
you to duplicate code when the same operation is triggered from several places
(toolbar button, context menu, keyboard shortcut).

**Solution** — Extract request details into a separate *command* class with a
single execution method. A command becomes a link between GUI and business
logic: the GUI object triggers the command, and the command delegates the work
to a *receiver* (a business-logic object). Commands are pre-configured with all
the data they need, can be reused across multiple UI elements, queued, or
executed later.

**Structure**

- **Sender (Invoker)** — holds a reference to a command and triggers it instead
  of sending the request directly to the receiver.
- **Command** — the interface, usually a single `execute` method.
- **Concrete Commands** — implement various requests, delegating the real work to
  a receiver while storing needed parameters.
- **Receiver** — contains the business logic; almost any object can be a
  receiver.
- **Client** — creates and configures concrete command objects, passing
  receivers and parameters, then associates commands with senders.

```mermaid
classDiagram
    class Invoker {
        -command: Command
        +executeCommand()
    }
    class Command {
        <<interface>>
        +execute()
    }
    class ConcreteCommand {
        -receiver: Receiver
        +execute()
    }
    class Receiver {
        +operation()
    }
    Invoker o--> Command
    Command <|.. ConcreteCommand
    ConcreteCommand --> Receiver
```

**When to use**

- When you want to parameterize objects with operations — for example,
  configurable buttons and menu items.
- When you want to queue operations, schedule their execution, or execute them
  remotely.
- When you want to implement reversible operations (undo/redo) by keeping a
  history of executed commands.

**Trade-offs**

- *Pros:* decouple classes that invoke operations from those that perform them
  (Single Responsibility); introduce new commands without breaking existing code
  (Open/Closed); implement undo/redo; support deferred execution; assemble simple
  commands into complex ones.
- *Cons:* the code may get more complicated, since you introduce a whole new
  layer between senders and receivers.

**Source** — https://refactoring.guru/design-patterns/command

## Interpreter

**Intent** — Interpreter is a behavioral pattern that defines a representation
for a simple language's grammar together with an interpreter that uses the
representation to evaluate sentences in that language. Each grammar rule is
modelled as a class, and a sentence becomes a tree of those objects.

**Problem** — Some problems recur often enough to be worth expressing as
sentences in a small, specialized language — search expressions, communication
protocols, arithmetic or boolean rules, domain-specific queries. Hard-coding
each such expression into its own bespoke class is inflexible: a new or
modified expression means changing code, and there is no uniform way to
evaluate the many variations.

**Solution** — Describe the language as a formal grammar, then give every
grammar rule its own class with a shared `interpret(context)` operation. A
*sentence* in the language is represented as an **abstract syntax tree (AST)**
built from instances of these classes. *Terminal* expressions are the leaves
(literals, variables) and interpret themselves directly; *nonterminal*
expressions hold child expressions and interpret by delegating to their
children and combining the results. A *context* object carries whatever state
interpretation needs — for example, the values bound to variables. The client
builds the AST and calls `interpret` on its root, and the request recurses
through the tree.

**Structure**

- **Abstract Expression** — declares the `interpret(context)` operation common
  to every node of the tree.
- **Terminal Expression** — implements `interpret` for the grammar's terminal
  symbols; has no children.
- **Nonterminal Expression** — holds one or more child expressions and
  implements `interpret` by delegating to them (one class per grammar rule that
  composes others).
- **Context** — holds the global information the interpreter needs, such as the
  values bound to variables.
- **Client** — builds (or is handed) the AST representing a sentence and invokes
  `interpret` on it.

```mermaid
classDiagram
    class AbstractExpression {
        <<interface>>
        +interpret(context)
    }
    class TerminalExpression {
        +interpret(context)
    }
    class NonterminalExpression {
        -children: AbstractExpression[]
        +interpret(context)
    }
    class Context
    AbstractExpression <|.. TerminalExpression
    AbstractExpression <|.. NonterminalExpression
    NonterminalExpression o--> AbstractExpression : children
    Client ..> AbstractExpression
    Client ..> Context
```

**When to use**

- When you have a simple language to interpret and can represent its statements
  as abstract syntax trees — a query language, a protocol description, or
  arithmetic/boolean rule expressions.
- When the grammar is small and stable. For complex grammars the class
  hierarchy becomes unmanageable, and a parser generator or compiler tooling is
  the better tool.
- When efficiency is not critical — walking the tree is not the fastest way to
  evaluate an expression.

**Trade-offs**

- *Pros:* the grammar's rules are explicit in the code, so each rule is easy to
  find and change; extending the language means adding a new expression class
  (Open/Closed); grammar and evaluation logic stay separate.
- *Cons:* one class per grammar rule means complex grammars produce a large,
  hard-to-maintain class hierarchy; tree traversal and dynamic dispatch add
  runtime overhead; and building the AST (parsing) is left to the client — the
  pattern does not address it.

**Source** — https://en.wikipedia.org/wiki/Interpreter_pattern (Gang of Four;
refactoring.guru does not catalog this pattern)

## Iterator

**Intent** — Iterator is a behavioral pattern that lets you traverse elements of
a collection without exposing its underlying representation (list, stack, tree,
and so on).

**Problem** — Collections are among the most common data types, and they hide
diverse internal structures: lists, stacks, trees, graphs. Whatever the
structure, clients need a way to access elements. Adding more and more traversal
algorithms (depth-first, breadth-first, random) directly into a collection
blurs its main responsibility — efficient data storage — and couples client code
to the concrete collection.

**Solution** — Extract the traversal behavior into a separate *iterator* object.
An iterator encapsulates the details of a traversal — the current position and
how many elements are left — so multiple iterators can traverse the same
collection independently and at the same time. All iterators implement the same
interface, so client code works with any collection or traversal algorithm as
long as the right iterator exists.

**Structure**

- **Iterator** — the interface declaring operations for traversal: fetch the next
  element, check whether the traversal is finished, and so on.
- **Concrete Iterators** — implement specific traversal algorithms, each keeping
  its own progress independently.
- **Collection** — the interface declaring methods for obtaining iterators.
- **Concrete Collections** — return new instances of a particular concrete
  iterator when asked.
- **Client** — works with both collections and iterators through their
  interfaces, staying decoupled from concrete classes.

```mermaid
classDiagram
    class Collection {
        <<interface>>
        +createIterator() Iterator
    }
    class ConcreteCollection {
        +createIterator() Iterator
    }
    class Iterator {
        <<interface>>
        +getNext()
        +hasMore() bool
    }
    class ConcreteIterator {
        -collection
        -position
        +getNext()
        +hasMore() bool
    }
    Collection <|.. ConcreteCollection
    Iterator <|.. ConcreteIterator
    ConcreteCollection ..> ConcreteIterator : creates
```

**When to use**

- When your collection has a complex data structure under the hood that you want
  to hide from clients (for convenience or security).
- When you want to reduce duplication of traversal code across your app.
- When you want your code to traverse different data structures, or when the
  types of those structures are unknown beforehand.

**Trade-offs**

- *Pros:* clean up client code and collections by extracting bulky traversal
  algorithms (Single Responsibility); implement new iterators and collections
  without breaking existing code (Open/Closed); iterate the same collection in
  parallel with independent iterators; delay and resume an iteration.
- *Cons:* overkill if your app only works with simple collections; using an
  iterator may be less efficient than going directly through elements of some
  specialized collections.

**Source** — https://refactoring.guru/design-patterns/iterator

## Mediator

**Intent** — Mediator is a behavioral pattern that lets you reduce chaotic
dependencies between objects. It restricts direct communication between objects
and forces them to collaborate only via a mediator object. Also known as
Intermediary or Controller.

**Problem** — A dialog for creating a profile has many controls — buttons,
checkboxes, text fields. As you wire up their interactions (a checkbox reveals a
hidden field; a submit button validates every control), the controls become
tightly coupled to each other. A control hardwired to another form's fields
cannot be reused elsewhere.

**Solution** — Stop the components from talking to each other directly. Instead,
they communicate indirectly by calling a special *mediator* object that
redirects calls to the appropriate components. A component depends only on a
single mediator class, not on dozens of its peers, so it becomes reusable. In a
GUI, the dialog itself often plays the mediator: controls notify it of events,
and it decides which other controls should react.

**Structure**

- **Components** — classes with business logic; each holds a reference to a
  mediator, typed as its interface, and notifies the mediator of events.
- **Mediator** — the interface declaring the notification method components use
  to communicate.
- **Concrete Mediator** — encapsulates the relationships between components and
  may keep references to them all, managing their interactions.
- **Components must not be aware of each other** — they only know the mediator.

```mermaid
classDiagram
    class Mediator {
        <<interface>>
        +notify(sender, event)
    }
    class ConcreteMediator {
        -componentA
        -componentB
        +notify(sender, event)
    }
    class ComponentA {
        -mediator: Mediator
    }
    class ComponentB {
        -mediator: Mediator
    }
    Mediator <|.. ConcreteMediator
    ComponentA --> Mediator
    ComponentB --> Mediator
    ConcreteMediator --> ComponentA
    ConcreteMediator --> ComponentB
```

**When to use**

- When it is hard to change some classes because they are tightly coupled to
  many others.
- When you cannot reuse a component in a different program because it is too
  dependent on other components.
- When you find yourself creating many component subclasses just to reuse basic
  behavior in various contexts.

**Trade-offs**

- *Pros:* extract communications into one place, easier to maintain (Single
  Responsibility); introduce new mediators without changing components
  (Open/Closed); reduce coupling between components; reuse components more easily.
- *Cons:* over time a mediator can evolve into a "god object" that is hard to
  maintain.

**Source** — https://refactoring.guru/design-patterns/mediator

## Memento

**Intent** — Memento is a behavioral pattern that lets you save and restore the
previous state of an object without revealing the details of its implementation.
Also known as Snapshot.

**Problem** — You are building a text editor with an undo feature. To roll back,
you need snapshots of the editor's state. But taking a snapshot from outside the
object means reading all its fields — and most objects hide their state in
private fields. Even if you could copy everything into a container, exposing that
data makes other classes depend on the editor's internals, so any change to the
editor's structure breaks them.

**Solution** — Delegate snapshot creation to the object that owns the state — the
*originator*. The originator produces a *memento*, a special object that stores a
snapshot of its state. The memento's contents are accessible only to the object
that produced it; other objects (*caretakers*) can only hold mementos and pass
them around via a limited interface, storing metadata but not touching the
state. This preserves encapsulation while enabling restore.

**Structure**

- **Originator** — can produce snapshots of its own state and restore its state
  from a snapshot when needed.
- **Memento** — a value object acting as a snapshot; usually immutable and passed
  the data through its constructor. Only the originator can access its full
  state.
- **Caretaker** — knows when and why to capture the originator's state and when to
  restore it; keeps a history (often a stack) of mementos but works with them
  only through a limited interface.

```mermaid
classDiagram
    class Originator {
        -state
        +save() Memento
        +restore(m: Memento)
    }
    class Memento {
        -state
        +getState()
    }
    class Caretaker {
        -history: Memento[]
        +undo()
    }
    Originator ..> Memento : creates
    Caretaker o--> Memento : stores
```

**When to use**

- When you want to produce snapshots of an object's state so you can restore a
  previous state (undo, rollback, transactions).
- When direct access to an object's fields, getters, or setters would violate its
  encapsulation.

**Trade-offs**

- *Pros:* produce snapshots without violating the originator's encapsulation;
  simplify the originator's code by letting the caretaker maintain the history of
  its state.
- *Cons:* the app may consume a lot of RAM if clients create mementos too often;
  caretakers should track the originator's lifecycle to destroy obsolete
  mementos; in most dynamic languages you cannot guarantee that a memento's state
  stays untouched.

**Source** — https://refactoring.guru/design-patterns/memento

## Observer

**Intent** — Observer is a behavioral pattern that lets you define a subscription
mechanism to notify multiple objects about any events that happen to the object
they are observing. Also known as Event-Subscriber or Listener.

**Problem** — A customer is interested in a particular product that is about to
arrive at a store. The customer could visit the store every day to check — but
most trips would be pointless while the product is out of stock. Alternatively,
the store could email every customer about every new product — spamming the ones
who do not care. There is a conflict between the customer (who wants timely news
about one product) and the store (which does not want to notify everyone).

**Solution** — Add a subscription mechanism to the *publisher* object so
individual *subscribers* can opt in or out of a stream of events. The publisher
keeps a list of subscriber references and, when an important event happens, goes
over that list and calls a specific notification method on each subscriber. All
subscribers implement the same interface, so the publisher stays decoupled from
their concrete classes and communicates only through that interface.

**Structure**

- **Publisher** — issues events of interest; contains subscription infrastructure
  to add and remove subscribers, and a mechanism to notify them.
- **Subscriber** — the interface declaring the notification method (usually a
  single `update`), possibly with parameters carrying event details.
- **Concrete Subscribers** — perform actions in response to notifications.
- **Client** — creates publisher and subscriber objects and registers subscribers
  for updates.

```mermaid
classDiagram
    class Publisher {
        -subscribers: Subscriber[]
        +subscribe(s: Subscriber)
        +unsubscribe(s: Subscriber)
        +notifySubscribers()
    }
    class Subscriber {
        <<interface>>
        +update(context)
    }
    class ConcreteSubscriber {
        +update(context)
    }
    Publisher o--> Subscriber : notifies
    Subscriber <|.. ConcreteSubscriber
```

**When to use**

- When changes to the state of one object may require changing other objects, and
  the actual set of objects is unknown beforehand or changes dynamically.
- When some objects in your app must observe others, but only for a limited time
  or in specific cases — subscribers can join and leave the list at will.

**Trade-offs**

- *Pros:* introduce new subscriber classes without changing the publisher's code
  (Open/Closed); establish relations between objects at runtime.
- *Cons:* subscribers are notified in random (unpredictable) order.

**Source** — https://refactoring.guru/design-patterns/observer

## State

**Intent** — State is a behavioral pattern that lets an object alter its behavior
when its internal state changes. It appears as if the object changed its class.

**Problem** — The pattern is closely related to the concept of a finite-state
machine: an object can be in one of a finite number of states, behaves
differently in each, and switches between them on certain events. Implemented
with conditionals, this means large `if`/`switch` statements that select behavior
by the current state value. As new states appear, these conditionals grow into
sprawling, hard-to-maintain code scattered across many methods.

**Solution** — Create a separate class for each possible state and move the
state-specific behavior into those classes. The original object — the *context* —
stores a reference to one of these state objects and delegates all
state-specific work to it. To change state, the context replaces its current
state object with another one implementing the same interface.

**Structure**

- **Context** — stores a reference to a concrete state object and delegates all
  state-specific work to it; interacts with states only through the state
  interface.
- **State** — the interface declaring methods that all concrete states implement.
- **Concrete States** — provide their own implementations of the state-specific
  methods, and may hold a backreference to the context.
- **State transitions** — either the context or the concrete states can trigger a
  transition by swapping the context's current state object.

```mermaid
classDiagram
    class Context {
        -state: State
        +changeState(s: State)
        +request()
    }
    class State {
        <<interface>>
        +handle()
    }
    class ConcreteStateA {
        +handle()
    }
    class ConcreteStateB {
        +handle()
    }
    Context o--> State
    State <|.. ConcreteStateA
    State <|.. ConcreteStateB
```

**When to use**

- When you have an object that behaves differently depending on its current
  state, the number of states is large, and state-specific code changes often.
- When you have a class polluted with massive conditionals that alter behavior
  according to the values of its fields.
- When you have a lot of duplicate code across similar states and transitions of
  a condition-based state machine.

**Trade-offs**

- *Pros:* organize the code related to particular states into separate classes
  (Single Responsibility); introduce new states without changing existing state
  classes or the context (Open/Closed); simplify the context by eliminating bulky
  state-machine conditionals.
- *Cons:* can be overkill if a state machine has only a few states or rarely
  changes.

**Source** — https://refactoring.guru/design-patterns/state

## Strategy

**Intent** — Strategy is a behavioral pattern that lets you define a family of
algorithms, put each of them into a separate class, and make their objects
interchangeable.

**Problem** — A navigation app started with route planning for roads. Then came
walking routes, public transport, cycling, and scenic tourist routes. Each
addition doubled the size of the main navigator class, made it hard to maintain,
increased the chance of bugs, and caused constant merge conflicts among
teammates editing the same huge class.

**Solution** — Take a class that does something specific in many different ways
and extract each algorithm into its own class called a *strategy*. The original
class — the *context* — keeps a reference to a strategy and delegates the work to
it rather than executing the algorithm itself. The context does not choose the
algorithm; the client passes in the desired strategy. The context talks to
strategies only through a generic interface, so you can swap strategies at
runtime.

**Structure**

- **Context** — maintains a reference to one of the concrete strategies and
  communicates with it only via the strategy interface.
- **Strategy** — the interface common to all concrete strategies; declares the
  method the context uses to execute a strategy.
- **Concrete Strategies** — implement the different variations of the algorithm.
- **Client** — creates a specific strategy object and passes it to the context;
  can replace the strategy at runtime.

```mermaid
classDiagram
    class Context {
        -strategy: Strategy
        +setStrategy(s: Strategy)
        +doWork()
    }
    class Strategy {
        <<interface>>
        +execute(data)
    }
    class ConcreteStrategyA {
        +execute(data)
    }
    class ConcreteStrategyB {
        +execute(data)
    }
    Context o--> Strategy
    Strategy <|.. ConcreteStrategyA
    Strategy <|.. ConcreteStrategyB
```

**When to use**

- When you want to use different variants of an algorithm within an object and be
  able to switch from one to another at runtime.
- When you have many similar classes that differ only in the way they execute
  some behavior.
- When you want to isolate the business logic of a class from the implementation
  details of algorithms that need not matter to it.
- When your class has a massive conditional statement that switches between
  different variants of the same algorithm.

**Trade-offs**

- *Pros:* swap algorithms used inside an object at runtime; isolate an
  algorithm's implementation details from the code that uses it; replace
  inheritance with composition; introduce new strategies without changing the
  context (Open/Closed).
- *Cons:* overkill if you have only a couple of algorithms that rarely change;
  clients must know the differences between strategies to pick the right one;
  modern languages with functional types (lambdas) may let you do the same
  without extra classes.

**Source** — https://refactoring.guru/design-patterns/strategy

## Template Method

**Intent** — Template Method is a behavioral pattern that defines the skeleton of
an algorithm in a superclass but lets subclasses override specific steps of the
algorithm without changing its structure.

**Problem** — A data-mining app analyzes documents in various formats — PDF, DOC,
CSV. The processing pipeline is nearly identical for all: open the file, extract
raw data, parse it, analyze it, produce a report. But the opening and parsing
steps differ by format. The first version duplicated the shared code in three
classes, and client code was full of conditionals choosing the right processing
class.

**Solution** — Break the algorithm into a series of steps, turn each step into a
method, and call these methods in sequence from a single *template method*. The
template method itself is not overridable; subclasses only override the
individual steps. Steps come in three flavors: *abstract steps* every subclass
must implement, *optional steps* with a default implementation that may be
overridden, and *hooks* — optional steps with empty bodies that provide extra
extension points at strategic locations.

**Structure**

- **Abstract Class** — declares the step methods and the template method that
  calls them in a fixed order.
- **Concrete Classes** — override some or all of the steps but never the template
  method itself.

```mermaid
classDiagram
    class AbstractClass {
        +templateMethod()
        #step1()
        #step2()
        #hook()
    }
    class ConcreteClassA {
        #step1()
        #step2()
    }
    class ConcreteClassB {
        #step1()
        #step2()
        #hook()
    }
    AbstractClass <|-- ConcreteClassA
    AbstractClass <|-- ConcreteClassB
```

**When to use**

- When you want to let clients extend only particular steps of an algorithm, but
  not the whole algorithm or its structure.
- When you have several classes that contain almost identical algorithms with
  minor differences; pulling the algorithm into a template method means changes
  to the common structure affect only the base class.

**Trade-offs**

- *Pros:* let clients override only certain parts of a large algorithm, making
  them less affected by changes to the rest; pull duplicate code up into a
  superclass.
- *Cons:* some clients may be limited by the algorithm's provided skeleton;
  suppressing a default step via a subclass may violate the Liskov Substitution
  Principle; template methods get harder to maintain as the number of steps
  grows.

**Source** — https://refactoring.guru/design-patterns/template-method

## Visitor

**Intent** — Visitor is a behavioral pattern that lets you separate algorithms
from the objects on which they operate.

**Problem** — Your team maintains a geographic-information system where geo data
is a huge graph of nodes — cities, industries, areas. You need to export the
graph to XML. Adding an export method to every node class is risky: the system's
architect will not allow changes to those stable production classes, and mixing
export code into the primary graph-navigation logic pollutes it, especially when
new export formats are later requested.

**Solution** — Place the new behavior into a separate *visitor* class instead of
integrating it into existing classes. The object that needs the operation is
passed to one of the visitor's methods, so the visitor can access whatever it
needs. To pick the right visitor method for each element type, the pattern uses
*double dispatch*: an element's `accept` method takes a visitor and calls the
visitor method that corresponds to the element's own class, so the element — not
a giant conditional — decides which method runs.

**Structure**

- **Visitor** — the interface declaring a set of visiting methods, one per
  concrete element class.
- **Concrete Visitor** — implements several versions of the same behavior,
  tailored to different concrete element classes.
- **Element** — the interface declaring an `accept` method that takes a visitor.
- **Concrete Element** — implements `accept` by calling the visitor method that
  matches its own class.
- **Client** — usually holds a collection of elements and passes visitors to them
  through the `accept` method.

```mermaid
classDiagram
    class Visitor {
        <<interface>>
        +visitCircle(c: Circle)
        +visitSquare(s: Square)
    }
    class ConcreteVisitor {
        +visitCircle(c: Circle)
        +visitSquare(s: Square)
    }
    class Element {
        <<interface>>
        +accept(v: Visitor)
    }
    class Circle {
        +accept(v: Visitor)
    }
    class Square {
        +accept(v: Visitor)
    }
    Visitor <|.. ConcreteVisitor
    Element <|.. Circle
    Element <|.. Square
    Circle ..> Visitor : accept -> visitCircle
    Square ..> Visitor : accept -> visitSquare
```

**When to use**

- When you need to perform an operation on all elements of a complex object
  structure (for example, an object tree).
- When you want to clean up the business logic of auxiliary behaviors by
  extracting them into visitor classes.
- When a behavior makes sense only in some classes of a class hierarchy and not
  in others.

**Trade-offs**

- *Pros:* introduce new behaviors that work with objects of different classes
  without changing those classes (Open/Closed); move multiple versions of the
  same behavior into one visitor class (Single Responsibility); a visitor can
  accumulate useful information while traversing a complex structure.
- *Cons:* you must update every visitor each time a class is added to or removed
  from the element hierarchy; visitors may lack access to the private fields and
  methods of the elements they are supposed to work with.

**Source** — https://refactoring.guru/design-patterns/visitor
