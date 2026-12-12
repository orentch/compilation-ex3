package types;

public class TypeClass extends Type
{
	/*********************************************************************/
	/* If this class does not extend a father class this should be null  */
	/*********************************************************************/
	public TypeClass father;

	/**************************************************/
	/* Gather up all data members in one place        */
	/* Note that data members coming from the AST are */
	/* packed together with the class methods         */
	/**************************************************/
	public TypeList dataMembers;
	
	/****************/
	/* CTROR(S) ... */
	/****************/
	public TypeClass(TypeClass father, String name, TypeList dataMembers)
	{
		this.name = name;
		this.father = father;
		this.dataMembers = dataMembers;
	}

	@Override
	public boolean isClass()
	{
		return true;
	}

	public boolean isSubclassOf(TypeClass other)
	{
		if (other == null)
		{
			return false;
		}
		for (TypeClass curr = this; curr != null; curr = curr.father)
		{
			if (curr == other || (curr.name != null && curr.name.equals(other.name)))
			{
				return true;
			}
		}
		return false;
	}

	public Type findMemberInCurrentClass(String memberName)
	{
		if (memberName == null)
		{
			return null;
		}
		for (TypeList it = dataMembers; it != null; it = it.tail)
		{
			if (it.head != null && memberName.equals(it.head.name))
			{
				return it.head;
			}
		}
		return null;
	}

	public Type findMember(String memberName)
	{
		for (TypeClass curr = this; curr != null; curr = curr.father)
		{
			Type member = curr.findMemberInCurrentClass(memberName);
			if (member != null)
			{
				return member;
			}
		}
		return null;
	}

	public void addMember(Type member)
	{
		TypeList node = new TypeList(member, null);
		if (dataMembers == null)
		{
			dataMembers = node;
			return;
		}
		TypeList curr = dataMembers;
		while (curr.tail != null)
		{
			curr = curr.tail;
		}
		curr.tail = node;
	}
}
