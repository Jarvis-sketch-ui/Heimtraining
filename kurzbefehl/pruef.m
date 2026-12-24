// Lässt Apples eigenen Code (WorkflowKit) Teile des Kurzbefehls einlesen und wieder ausgeben: Was er nicht versteht, fehlt danach.
#import <Foundation/Foundation.h>
#import <dlfcn.h>
#import <objc/runtime.h>
#import <objc/message.h>
#define P(...) do { printf("%s\n", [[NSString stringWithFormat:__VA_ARGS__] UTF8String]); } while (0)
static SEL SS(void) { return sel_registerName("initWithSerializedRepresentation:variableProvider:parameter:"); }
static NSString *xml(id o) { NSData *d = o ? [NSPropertyListSerialization dataWithPropertyList:o format:NSPropertyListXMLFormat_v1_0 options:0 error:nil] : nil; return d ? [[NSString alloc] initWithData:d encoding:NSUTF8StringEncoding] : [NSString stringWithFormat:@"kein plist: %@", o]; }
int main(int argc, char **argv) { @autoreleasepool {
  setvbuf(stdout, NULL, _IOLBF, 0);
  for (NSString *f in @[@"/System/Library/PrivateFrameworks/ContentKit.framework/ContentKit", @"/System/Library/PrivateFrameworks/WorkflowKit.framework/WorkflowKit"]) dlopen(f.UTF8String, RTLD_NOW);
  if (argc < 3) { unsigned k = 0; Class *L = objc_copyClassList(&k); NSMutableArray *N = [NSMutableArray array]; for (unsigned i = 0; i < k; i++) if (class_getInstanceMethod(L[i], SS())) [N addObject:@(class_getName(L[i]))]; P(@"%@", [[N sortedArrayUsingSelector:@selector(compare:)] componentsJoinedByString:@"\n"]); return 0; }
  NSDictionary *w = [NSDictionary dictionaryWithContentsOfFile:@(argv[1])]; NSArray *A = w[@"WFWorkflowActions"]; id rep = A[atoi(argv[2])][@"WFWorkflowActionParameters"][@(argv[3])]; Class c = NSClassFromString(@(argv[4]));
  if (!rep || !c) { P(@"fehlt: %@ %@", rep ? @"" : @"Wert", c ? @"" : @"Klasse"); return 1; }
  id st = ((id(*)(id, SEL, id, id, id))objc_msgSend)([c alloc], SS(), rep, nil, nil); P(@"%s %s: %@", argv[4], argv[3], st ? @"gelesen" : @"NICHT gelesen"); if (!st) return 2;
  id zur = [st respondsToSelector:sel_registerName("serializedRepresentation")] ? ((id(*)(id, SEL))objc_msgSend)(st, sel_registerName("serializedRepresentation")) : nil;
  P(@"gleich: %@", [zur isEqual:rep] ? @"ja" : @"nein"); if (![zur isEqual:rep]) P(@"zurück:\n%@", xml(zur)); P(@"Beschreibung: %@", [st description]);
} return 0; }
