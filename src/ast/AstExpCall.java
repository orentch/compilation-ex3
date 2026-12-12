package ast;

import types.*;

import symboltable.*;

public class AstExpCall extends AstExp
{
	/****************/
	/* DATA MEMBERS */
	/****************/
	public String funcName;
	public AstExpList params;
	public AstExpVar var;

	/******************/
	/* CONSTRUCTOR(S) */
	/******************/
	public AstExpCall(String funcName, AstExpList params)
	{
		/******************************/
		/* SET A UNIQUE SERIAL NUMBER */
		/******************************/
		serialNumber = AstNodeSerialNumber.getFresh();

		this.funcName = funcName;
		this.params = params;
	}

	public AstExpCall(AstExpVar var, String funcName, AstExpList params)
	{
		serialNumber = AstNodeSerialNumber.getFresh();
		this.var = var;
		this.funcName = funcName;
		this.params = params;
	}

	/************************************************/
	/* The printing message for a call exp AST node */
	/************************************************/
	public void printMe()
	{
		/********************************/
		/* AST NODE TYPE = AST CALL EXP */
		/********************************/
		System.out.format("CALL(%s)\nWITH:\n",funcName);

		/***************************************/
		/* RECURSIVELY PRINT params + body ... */
		/***************************************/
		if (params != null) params.printMe();
		
		/***************************************/
		/* PRINT Node to AST GRAPHVIZ DOT file */
		/***************************************/
		AstGraphviz.getInstance().logNode(
                serialNumber,
			String.format("CALL(%s)\nWITH",funcName));
		
		/****************************************/
		/* PRINT Edges to AST GRAPHVIZ DOT file */
		/****************************************/
		AstGraphviz.getInstance().logEdge(serialNumber,params.serialNumber);
	}

	@Override
	public Type semantMe()
	{
		SymbolTable st = SymbolTable.getInstance();
		TypeFunction funcType = null;

		if (var != null)
		{
			/* [1] Qualified method call: var.funcName(...) */
			Type varType = var.semantMe();
			if (varType == null || !(varType instanceof TypeClass))
			{
				throwError();
			}
			Type member = ((TypeClass) varType).findMember(funcName);
			if (member == null || !(member instanceof TypeFunction))
			{
				throwError();
			}
			funcType = (TypeFunction) member;
		}
		else
		{
			/* [2] Unqualified call: funcName(...) */
			if (st.currentClass != null)
			{
				/* Local variable/parameter shadowing a function name is illegal */
				if (st.findInMethodScope(funcName) != null)
				{
					throwError();
				}

				/* Check own or inherited class methods first */
				Type member = st.currentClass.findMember(funcName);
				if (member != null)
				{
					if (!(member instanceof TypeFunction))
					{
						throwError();
					}
					funcType = (TypeFunction) member;
				}
			}

			/* Fall back to global function lookup */
			if (funcType == null)
			{
				Type f = st.findValue(funcName);
				if (f == null || !(f instanceof TypeFunction))
				{
					throwError();
				}
				funcType = (TypeFunction) f;
			}
		}

		/* [3] Verify argument count and types */
		TypeList expIt = funcType.params;
		AstExpList actIt = params;
		while (expIt != null && actIt != null)
		{
			Type argType = actIt.head.semantMe();
			if (!Type.canAssign(expIt.head, argType))
			{
				actIt.head.throwError();
			}
			expIt = expIt.tail;
			actIt = actIt.tail;
		}

		if (expIt != null || actIt != null)
		{
			throwError();
		}

		return funcType.returnType;
	}
}
